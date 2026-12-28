// AEGIS native parallel SHA-256d nonce scanner.
// Finite-range, operator-supplied work only. No pool/network/wallet code.
#include <openssl/sha.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <exception>
#include <functional>
#include <iomanip>
#include <iostream>
#include <limits>
#include <mutex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

namespace {
constexpr std::uint64_t kNonceSpace = (1ULL << 32);
using Bytes32 = std::array<unsigned char, 32>;
using HeaderPrefix = std::array<unsigned char, 76>;

unsigned int hex_digit(char c) {
    if (c >= '0' && c <= '9') return static_cast<unsigned int>(c - '0');
    if (c >= 'a' && c <= 'f') return static_cast<unsigned int>(c - 'a' + 10);
    if (c >= 'A' && c <= 'F') return static_cast<unsigned int>(c - 'A' + 10);
    throw std::invalid_argument("hex input contains a non-hexadecimal character");
}

template <std::size_t N>
std::array<unsigned char, N> parse_hex(const std::string& value, const char* name) {
    if (value.size() != N * 2) {
        throw std::invalid_argument(std::string(name) + " must contain exactly " + std::to_string(N * 2) + " hex characters");
    }
    std::array<unsigned char, N> out{};
    for (std::size_t i = 0; i < N; ++i) {
        out[i] = static_cast<unsigned char>((hex_digit(value[2 * i]) << 4) | hex_digit(value[2 * i + 1]));
    }
    return out;
}

std::uint64_t parse_u64(const std::string& value, const char* name) {
    std::size_t used = 0;
    const auto parsed = std::stoull(value, &used, 10);
    if (used != value.size()) throw std::invalid_argument(std::string("invalid ") + name);
    return parsed;
}

bool meets_target_le(const unsigned char digest[SHA256_DIGEST_LENGTH], const Bytes32& target_le) {
    // SHA-256d proof-of-work interprets the raw digest as a little-endian integer.
    for (int i = 31; i >= 0; --i) {
        if (digest[i] < target_le[static_cast<std::size_t>(i)]) return true;
        if (digest[i] > target_le[static_cast<std::size_t>(i)]) return false;
    }
    return true; // equality is valid
}

std::string to_hex(const unsigned char* data, std::size_t size) {
    std::ostringstream out;
    out << std::hex << std::setfill('0');
    for (std::size_t i = 0; i < size; ++i) out << std::setw(2) << static_cast<unsigned int>(data[i]);
    return out.str();
}

struct Shared {
    std::atomic<std::uint64_t> next;
    std::atomic<std::uint64_t> hashes{0};
    std::atomic<bool> found{false};
    std::mutex result_mutex;
    std::uint32_t nonce{0};
    Bytes32 digest{};
};

void worker(const HeaderPrefix& prefix, const Bytes32& target_le,
            std::uint64_t stop, std::uint64_t chunk, Shared& shared) {
    std::array<unsigned char, 80> header{};
    std::copy(prefix.begin(), prefix.end(), header.begin());
    std::uint64_t local_hashes = 0;

    while (!shared.found.load(std::memory_order_relaxed)) {
        const std::uint64_t begin = shared.next.fetch_add(chunk, std::memory_order_relaxed);
        if (begin >= stop) break;
        const std::uint64_t end = std::min(stop, begin + chunk);

        for (std::uint64_t n = begin; n < end; ++n) {
            if (shared.found.load(std::memory_order_relaxed)) break;
            const auto nonce = static_cast<std::uint32_t>(n);
            header[76] = static_cast<unsigned char>(nonce & 0xff);
            header[77] = static_cast<unsigned char>((nonce >> 8) & 0xff);
            header[78] = static_cast<unsigned char>((nonce >> 16) & 0xff);
            header[79] = static_cast<unsigned char>((nonce >> 24) & 0xff);

            unsigned char first[SHA256_DIGEST_LENGTH];
            unsigned char second[SHA256_DIGEST_LENGTH];
            SHA256(header.data(), header.size(), first);
            SHA256(first, sizeof(first), second);
            ++local_hashes;

            if (meets_target_le(second, target_le)) {
                bool expected = false;
                if (shared.found.compare_exchange_strong(expected, true, std::memory_order_relaxed)) {
                    std::lock_guard<std::mutex> lock(shared.result_mutex);
                    shared.nonce = nonce;
                    std::copy(second, second + SHA256_DIGEST_LENGTH, shared.digest.begin());
                }
                break;
            }
        }
    }
    shared.hashes.fetch_add(local_hashes, std::memory_order_relaxed);
}
} // namespace

int main(int argc, char** argv) {
    if (argc != 6 && argc != 7) {
        std::cerr << "Usage: aegis_sha256d_worker <header76_hex> <target256_be_hex> <start_nonce> <stop_nonce_exclusive> <threads> [chunk_size]\n";
        return 2;
    }

    try {
        const HeaderPrefix prefix = parse_hex<76>(argv[1], "header prefix");
        const Bytes32 target_be = parse_hex<32>(argv[2], "target");
        Bytes32 target_le{};
        std::reverse_copy(target_be.begin(), target_be.end(), target_le.begin());

        const std::uint64_t start = parse_u64(argv[3], "start nonce");
        const std::uint64_t stop = parse_u64(argv[4], "stop nonce");
        const std::uint64_t thread_count = parse_u64(argv[5], "thread count");
        const std::uint64_t chunk = argc == 7 ? parse_u64(argv[6], "chunk size") : 4096;

        if (start > stop || stop > kNonceSpace) throw std::invalid_argument("nonce range must satisfy 0 <= start <= stop <= 2^32");
        if (thread_count == 0 || thread_count > 256) throw std::invalid_argument("threads must be between 1 and 256");
        if (chunk == 0 || chunk > kNonceSpace) throw std::invalid_argument("chunk size must be between 1 and 2^32");

        Shared shared;
        shared.next.store(start);
        const auto began = std::chrono::steady_clock::now();
        std::vector<std::thread> workers;
        workers.reserve(static_cast<std::size_t>(thread_count));
        for (std::uint64_t i = 0; i < thread_count; ++i) {
            workers.emplace_back(worker, std::cref(prefix), std::cref(target_le), stop, chunk, std::ref(shared));
        }
        for (auto& thread : workers) thread.join();
        const auto elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - began).count();
        const auto hashes = shared.hashes.load();
        const double rate = elapsed > 0.0 ? static_cast<double>(hashes) / elapsed : 0.0;

        std::cout << "threads=" << thread_count << "\n"
                  << "hashes_checked=" << hashes << "\n"
                  << "elapsed_seconds=" << std::fixed << std::setprecision(6) << elapsed << "\n"
                  << "hashrate_hps=" << std::setprecision(2) << rate << "\n";
        if (shared.found.load()) {
            std::cout << "result=FOUND\nnonce=" << shared.nonce
                      << "\ndigest_raw_hex=" << to_hex(shared.digest.data(), shared.digest.size()) << "\n";
        } else {
            std::cout << "result=RANGE_EXHAUSTED\n";
        }
        std::cout << "NOTICE=local finite-range scan only; no pool, share submission, wallet, or payout\n";
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "ERROR: " << ex.what() << "\n";
        return 2;
    }
}
