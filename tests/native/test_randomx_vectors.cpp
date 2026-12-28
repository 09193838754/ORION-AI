#include <randomx.h>

#include <array>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>

namespace {
std::string to_hex(const std::array<unsigned char, RANDOMX_HASH_SIZE>& hash) {
    std::ostringstream out;
    out << std::hex << std::setfill('0');
    for (const auto byte : hash) {
        out << std::setw(2) << static_cast<unsigned int>(byte);
    }
    return out.str();
}
}  // namespace

int main() {
    // Official RandomX upstream test vector from src/tests/tests.cpp:
    // key="test key 000", input="This is a test".
    // Upstream currently publishes separate expected values for V1 and V2.
    constexpr char key[] = "test key 000";
    constexpr char input[] = "This is a test";
    constexpr char expected_v1[] =
        "639183aae1bf4c9a35884cb46b09cad9175f04efd7684e7262a0ac1c2f0b4e3f";
    constexpr char expected_v2[] =
        "22ec6b861b3eb23686b2efbad69513c967ecfce80983df66c9c5b4fbfb4cdb6f";

    randomx_cache* cache = randomx_alloc_cache(RANDOMX_FLAG_DEFAULT);
    if (cache == nullptr) {
        std::cerr << "FAIL: RandomX cache allocation failed\n";
        return 1;
    }

    randomx_init_cache(cache, key, sizeof(key) - 1);
    randomx_vm* vm = randomx_create_vm(RANDOMX_FLAG_DEFAULT, cache, nullptr);
    if (vm == nullptr) {
        randomx_release_cache(cache);
        std::cerr << "FAIL: RandomX VM creation failed\n";
        return 1;
    }

    std::array<unsigned char, RANDOMX_HASH_SIZE> hash{};
    randomx_calculate_hash(vm, input, sizeof(input) - 1, hash.data());
    const std::string actual = to_hex(hash);

    randomx_destroy_vm(vm);
    randomx_release_cache(cache);

    if (actual != expected_v1 && actual != expected_v2) {
        std::cerr << "FAIL: upstream RandomX vector mismatch\n"
                  << "actual=" << actual << "\n";
        return 1;
    }

    std::cout << "PASS: official RandomX vector (" 
              << (actual == expected_v1 ? "V1" : "V2") << ")\n";
    return 0;
}
