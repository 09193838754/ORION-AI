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
        self.assertIn("pool_target32", source)
        self.assertIn("digest.data() + 24", source)
        self.assertIn("0xFFFFFFFFFFFFFFFFULL / divisor", source)
        self.assertNotIn("curl_easy", source)
        self.assertNotIn("stratum", source.lower())


if __name__ == "__main__":
    unittest.main()
