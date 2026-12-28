#include "pow_target.hpp"

#include <cstdint>
#include <stdexcept>

namespace {
void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}
}

int main() {
    // Known-value vector for the four-byte little-endian pool target formula.
    const unsigned char pool_target[4] = {0xB8, 0x8D, 0x06, 0x00};
    const std::uint64_t target = aegis::pow::pool_target_u64(pool_target, 4);
    require(target == 0x00068DB8BAC710CBULL, "target expansion vector mismatch");

    aegis::pow::Digest digest{};
    const std::uint64_t below = target - 1;
    for (unsigned int i = 0; i < 8; ++i) {
        digest[24 + i] = static_cast<unsigned char>((below >> (8 * i)) & 0xFF);
    }
    require(aegis::pow::hash_meets_pool_target(digest, target),
            "hash below target must pass");

    for (unsigned int i = 0; i < 8; ++i) {
        digest[24 + i] = static_cast<unsigned char>((target >> (8 * i)) & 0xFF);
    }
    require(!aegis::pow::hash_meets_pool_target(digest, target),
            "hash equal to target must fail");

    const unsigned char zero_target[4] = {0, 0, 0, 0};
    bool rejected = false;
    try {
        (void)aegis::pow::pool_target_u64(zero_target, 4);
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    require(rejected, "zero pool target must be rejected");

    bool bad_size_rejected = false;
    try {
        (void)aegis::pow::pool_target_u64(pool_target, 3);
    } catch (const std::invalid_argument&) {
        bad_size_rejected = true;
    }
    require(bad_size_rejected, "non-four-byte pool target must be rejected");
    return 0;
}
