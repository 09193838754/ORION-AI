import pathlib
import unittest


class RandomXBackendIntegrationTests(unittest.TestCase):
    def test_randomx_backend_is_optional_and_does_not_break_sha256d(self):
        cmake = pathlib.Path("aegis_miner/native/CMakeLists.txt").read_text()
        self.assertIn("find_path(RANDOMX_INCLUDE_DIR randomx.h)", cmake)
        self.assertIn("find_library(RANDOMX_LIBRARY NAMES randomx)", cmake)
        self.assertIn("add_executable(aegis_randomx_worker randomx_worker.cpp)", cmake)
        self.assertIn("add_executable(aegis_sha256d_worker sha256d_worker.cpp)", cmake)

    def test_randomx_worker_has_finite_range_and_no_network_client(self):
        source = pathlib.Path("aegis_miner/native/randomx_worker.cpp").read_text()
        self.assertIn("stop > kNonceSpace", source)
        self.assertIn("randomx_calculate_hash", source)
        self.assertIn("aegis::pow::pool_target_u64", source)
        self.assertIn("aegis::pow::hash_meets_pool_target", source)
        self.assertIn("catch (...)", source)
        self.assertIn("shared.found.store(true, std::memory_order_relaxed)", source)
        self.assertIn("if (thread.joinable()) thread.join();", source)
        self.assertNotIn("curl_easy", source)
        self.assertNotIn("stratum", source.lower())

    def test_pool_target_helpers_are_included_in_native_validation(self):
        helper = pathlib.Path("aegis_miner/native/pow_target.hpp").read_text()
        cmake = pathlib.Path("aegis_miner/native/CMakeLists.txt").read_text()
        self.assertIn("digest[24 + i]", helper)
        self.assertIn("0xFFFFFFFFFFFFFFFFULL / divisor", helper)
        self.assertIn("add_test(NAME aegis_pow_target_test", cmake)


if __name__ == "__main__":
    unittest.main()
