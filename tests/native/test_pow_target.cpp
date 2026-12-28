#include "pow_target.hpp"

#include <cassert>
#include <cstdint>
#include <stdexcept>

int main() {
    // Independent known-value vector from XMRig's uint32 -> uint64 formula.
    const unsigned char pool_target[4] = {0xB8, 0x8D, 0x06, 0x00};
    const std::uint64_t target = aegis::pow::pool_target_u64(pool_target, 4);
    assert(target == 0x00068DB8BAC710CBULL);

    aegis::pow::Digest digest{};
    // Hash word is little-endian bytes 24..31.
    const std::uint64_t below = target - 1;
    for (unsigned int i = 0; i < 8; ++i) {
        digest[24 + i] = static_cast<unsigned char>((below >> (8 * i)) & 0xFF);
    }
    assert(aegis::pow::hash_meets_pool_target(digest, target));

    const std::uint64_t equal = target;
    for (unsigned int i = 0; i < 8; ++i) {
        digest[24 + i] = static_cast<unsigned char>((equal >> (8 * i)) & 0xFF);
    }
    assert(!aegis::pow::hash_meets_pool_target(digest, target));

    const unsigned char zero_target[4] = {0, 0, 0, 0};
    bool rejected = false;
    try {
        (void)aegis::pow::pool_target_u64(zero_target, 4);
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    assert(rejected);
    return 0;
}
