#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <stdexcept>

namespace aegis::pow {

using Digest = std::array<unsigned char, 32>;

// XMRig Job::setTarget semantics for a four-byte little-endian pool target.
inline std::uint64_t pool_target_u64(const unsigned char* bytes, std::size_t size) {
    if (bytes == nullptr || size != 4) {
        throw std::invalid_argument("pool target must be exactly four bytes");
    }
    const std::uint32_t target32 =
        static_cast<std::uint32_t>(bytes[0]) |
        (static_cast<std::uint32_t>(bytes[1]) << 8) |
        (static_cast<std::uint32_t>(bytes[2]) << 16) |
        (static_cast<std::uint32_t>(bytes[3]) << 24);
    if (target32 == 0) {
        throw std::invalid_argument("pool target must be non-zero");
    }
    const std::uint64_t divisor = 0xFFFFFFFFULL / target32;
    if (divisor == 0) {
        throw std::invalid_argument("pool target expansion divisor is zero");
    }
    return 0xFFFFFFFFFFFFFFFFULL / divisor;
}

// RandomX pool share check used by XMRig: LE uint64 at digest byte offset 24.
inline bool hash_meets_pool_target(const Digest& digest, std::uint64_t target64) {
    std::uint64_t hash_word = 0;
    for (unsigned int i = 0; i < 8; ++i) {
        hash_word |= static_cast<std::uint64_t>(digest[24 + i]) << (8 * i);
    }
    return hash_word < target64;
}

} // namespace aegis::pow
