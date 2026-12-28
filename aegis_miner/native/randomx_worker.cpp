// AEGIS optional RandomX CPU proof-of-work scanner.
// Finite local ranges only. No pool protocol, network, wallet, or payout code.
#include <randomx.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <exception>
#include <functional>
#include <iomanip>
#include <iostream>
#include <limits>
#include <memory>
#include <mutex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

namespace {
constexpr std::uint64_t kNonceSpace = (1ULL << 32);
using Digest = std::array<unsigned char, RANDOMX_HASH_SIZE>;

unsigned int hex_digit(char c) {
    if (c >= '0' && c <= '9') return static_cast<unsigned int>(c - '0');
    if (c >= 'a' && c <= 'f') return static_cast<unsigned int>(c - 'a' + 10);
    if (c >= 'A' && c <= 'F') return static_cast<unsigned int>(c - 'A' + 10);
    throw std::invalid_argument("hex input contains a non-hexadecimal character");
}

std::vector<unsigned char> parse_hex(const std::string& value, const char* name) {
    if (value.empty() || value.size() % 2 != 0) {
        throw std::invalid_argument(std::string(name) + " must be non-empty even-length hex");
    }
    std::vector<unsigned char> out(value.size() / 2);
    for (std::size_t i = 0; i < out.size(); ++i) {
        out[i] = static_cast<unsigned char>((hex_digit(value[2 * i]) << 4) |
                                             hex_digit(value[2 * i + 1]));
    }
    return out;
}

std::uint64_t parse_u64(const std::string& value, const char* name) {
    std::size_t used = 0;
    const auto parsed = std::stoull(value, &used, 10);
    if (used != value.size()) throw std::invalid_argument(std::string("invalid ") + name);
    return parsed;
}

struct Target {
    bool pool_u32_le{false};
    Digest full_le{};
    std::uint64_t pool_target64{0};
};

bool meets_target(const Digest& digest, const Target& target) {
    if (target.pool_u32_le) {
        // Match the audited XMRig RandomX check on little-endian platforms:
        // uint64_t(hash + 24) < expanded pool target.
        std::uint64_t hash_word = 0;
        std::memcpy(&hash_word, digest.data() + 24, sizeof(hash_word));
        return hash_word < target.pool_target64;
    }
    for (int i = RANDOMX_HASH_SIZE - 1; i >= 0; --i) {
        if (digest[static_cast<std::size_t>(i)] < target.full_le[static_cast<std::size_t>(i)]) return true;
        if (digest[static_cast<std::size_t>(i)] > target.full_le[static_cast<std::size_t>(i)]) return false;
    }
    return true;
}

std::string to_hex(const Digest& data) {
    std::ostringstream out;
    out << std::hex << std::setfill('0');
    for (unsigned char byte : data) out << std::setw(2) << static_cast<unsigned int>(byte);
    return out.str();
}

struct Shared {
    std::atomic<std::uint64_t> next{0};
    std::atomic<std::uint64_t> hashes{0};
    std::atomic<bool> found{false};
    std::mutex result_mutex;
    std::uint32_t nonce{0};
    Digest digest{};
};

void worker(randomx_vm* vm, const std::vector<unsigned char>& blob,
            std::size_t nonce_offset, const Target& target,
            std::uint64_t stop, std::uint64_t chunk, Shared& shared) {
    // Each thread receives its own VM, allocated before threads are launched.
    auto input = blob;
    std::uint64_t local_hashes = 0;

    while (!shared.found.load(std::memory_order_relaxed)) {
        const std::uint64_t begin = shared.next.fetch_add(chunk, std::memory_order_relaxed);
        if (begin >= stop) break;
        const std::uint64_t end = std::min(stop, begin + chunk);
        for (std::uint64_t n = begin; n < end; ++n) {
            if (shared.found.load(std::memory_order_relaxed)) break;
            const auto nonce = static_cast<std::uint32_t>(n);
            input[nonce_offset] = static_cast<unsigned char>(nonce & 0xff);
            input[nonce_offset + 1] = static_cast<unsigned char>((nonce >> 8) & 0xff);
            input[nonce_offset + 2] = static_cast<unsigned char>((nonce >> 16) & 0xff);
            input[nonce_offset + 3] = static_cast<unsigned char>((nonce >> 24) & 0xff);
            Digest digest{};
            randomx_calculate_hash(vm, input.data(), input.size(), digest.data());
            ++local_hashes;
            if (meets_target(digest, target)) {
                bool expected = false;
                if (shared.found.compare_exchange_strong(expected, true, std::memory_order_relaxed)) {
                    std::lock_guard<std::mutex> lock(shared.result_mutex);
                    shared.nonce = nonce;
                    shared.digest = digest;
                }
                break;
            }
        }
    }
    shared.hashes.fetch_add(local_hashes, std::memory_order_relaxed);
}
} // namespace

int main(int argc, char** argv) {
    if (argc != 8 && argc != 9) {
        std::cerr << "Usage: aegis_randomx_worker <blob_hex> <seed_key_hex> <nonce_offset> "
                     "<target_hex (4-byte pool LE or legacy 32-byte BE)> <start_nonce> <stop_nonce_exclusive> <threads> [chunk_size]\n";
        return 2;
    }

    randomx_cache* cache = nullptr;
    try {
        const auto blob = parse_hex(argv[1], "blob");
        const auto seed = parse_hex(argv[2], "seed key");
        const auto nonce_offset = static_cast<std::size_t>(parse_u64(argv[3], "nonce offset"));
        const auto target_bytes = parse_hex(argv[4], "target");
        const auto start = parse_u64(argv[5], "start nonce");
        const auto stop = parse_u64(argv[6], "stop nonce");
        const auto thread_count = parse_u64(argv[7], "thread count");
        const auto chunk = argc == 9 ? parse_u64(argv[8], "chunk size") : 64;

        if (blob.size() > 4096 || blob.size() < 4 ||
            nonce_offset > blob.size() || blob.size() - nonce_offset < 4)
            throw std::invalid_argument("blob must be 4..4096 bytes and contain the 4-byte nonce field");
        if (seed.empty() || seed.size() > 60)
            throw std::invalid_argument("RandomX seed key must contain 1..60 bytes");
        Target target{};
        if (target_bytes.size() == 4) {
            // Monero-style Stratum target: four bytes, little-endian uint32.
            const std::uint32_t pool_target32 =
                static_cast<std::uint32_t>(target_bytes[0]) |
                (static_cast<std::uint32_t>(target_bytes[1]) << 8) |
                (static_cast<std::uint32_t>(target_bytes[2]) << 16) |
                (static_cast<std::uint32_t>(target_bytes[3]) << 24);
            if (pool_target32 == 0)
                throw std::invalid_argument("pool target must be non-zero");
            const std::uint64_t divisor = 0xFFFFFFFFULL / pool_target32;
            if (divisor == 0)
                throw std::invalid_argument("pool target expansion divisor is zero");
            target.pool_u32_le = true;
            target.pool_target64 = 0xFFFFFFFFFFFFFFFFULL / divisor;
        } else if (target_bytes.size() == RANDOMX_HASH_SIZE) {
            // Legacy local benchmark mode: 32-byte big-endian target.
            std::reverse_copy(target_bytes.begin(), target_bytes.end(), target.full_le.begin());
        } else {
            throw std::invalid_argument("target must be 4-byte pool LE or 32-byte legacy BE");
        }
        if (start >= stop || stop > kNonceSpace)
            throw std::invalid_argument("nonce range must satisfy 0 <= start < stop <= 2^32");
        if (thread_count == 0 || thread_count > 256)
            throw std::invalid_argument("threads must be between 1 and 256");
        if (chunk == 0 || chunk > kNonceSpace)
            throw std::invalid_argument("chunk size must be between 1 and 2^32");

        Digest target_le{};
        std::reverse_copy(target_bytes.begin(), target_bytes.end(), target_le.begin());

        // Light mode: cache only, no multi-gigabyte dataset allocation.
        cache = randomx_alloc_cache(RANDOMX_FLAG_DEFAULT);
        if (!cache) throw std::runtime_error("RandomX cache allocation failed (memory unavailable)");
        randomx_init_cache(cache, seed.data(), seed.size());

        Shared shared;
        shared.next.store(start);
        const auto began = std::chrono::steady_clock::now();
        std::vector<randomx_vm*> vms;
        vms.reserve(static_cast<std::size_t>(thread_count));
        for (std::uint64_t i = 0; i < thread_count; ++i) {
            randomx_vm* vm = randomx_create_vm(RANDOMX_FLAG_DEFAULT, cache, nullptr);
            if (!vm) {
                for (auto* allocated : vms) randomx_destroy_vm(allocated);
                throw std::runtime_error("RandomX VM allocation failed");
            }
            vms.push_back(vm);
        }
        std::vector<std::thread> workers;
        workers.reserve(static_cast<std::size_t>(thread_count));
        for (auto* vm : vms) {
            workers.emplace_back(worker, vm, std::cref(blob), nonce_offset,
                                 std::cref(target), stop, chunk, std::ref(shared));
        }
        for (auto& thread : workers) thread.join();
        for (auto* vm : vms) randomx_destroy_vm(vm);
        const auto elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - began).count();
        const auto hashes = shared.hashes.load();
        const double rate = elapsed > 0.0 ? static_cast<double>(hashes) / elapsed : 0.0;

        std::cout << "algorithm=RandomX\nthreads=" << thread_count
                  << "\nhashes_checked=" << hashes
                  << "\nelapsed_seconds=" << std::fixed << std::setprecision(6) << elapsed
                  << "\nhashrate_hps=" << std::setprecision(2) << rate << "\n";
        if (shared.found.load()) {
            std::cout << "result=FOUND\nnonce=" << shared.nonce
                      << "\ndigest_raw_hex=" << to_hex(shared.digest) << "\n";
        } else {
            std::cout << "result=RANGE_EXHAUSTED\n";
        }
        std::cout << "NOTICE=finite local RandomX scan only; no pool, share submission, wallet, or payout\n";
        randomx_release_cache(cache);
        return 0;
    } catch (const std::exception& ex) {
        if (cache) randomx_release_cache(cache);
        std::cerr << "ERROR: " << ex.what() << "\n";
        return 2;
    }
}
