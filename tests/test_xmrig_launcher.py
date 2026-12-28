import unittest
from unittest.mock import patch

from aegis_miner.xmrig_launcher import build_command, validate_pool


class XMRigLauncherTests(unittest.TestCase):
    def test_pool_url_is_normalized(self):
        self.assertEqual(validate_pool("stratum+ssl://pool.example:443"), "pool.example:443")
        self.assertEqual(validate_pool("pool.example:3333"), "pool.example:3333")

    def test_rejects_embedded_credentials_and_bad_port(self):
        for value in ("user:pass@pool.example:3333", "pool.example:99999",
                      "stratum+tcp://u:p@pool.example:3333"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_pool(value)

    def test_command_is_argument_vector_not_shell(self):
        wallet = "4" + "A" * 94
        command = build_command("/usr/bin/xmrig", "pool.example:3333",
                                wallet, 2, max_cpu_percent=40)
        self.assertEqual(command[0], "/usr/bin/xmrig")
        self.assertIn("--algo=rx/0", command)
        self.assertIn("--threads=2", command)
        self.assertIn("--cpu-max-threads-hint=40", command)
        self.assertFalse(any(" " in part for part in command))

    def test_tls_flag(self):
        wallet = "4" + "A" * 94
        command = build_command("xmrig", "stratum+ssl://pool.example:443",
                                wallet, 1)
        self.assertIn("--tls", command)

    def test_rejects_excess_threads_and_invalid_wallet(self):
        with self.assertRaises(ValueError):
            build_command("xmrig", "pool.example:3333", "bad", 1)
        with self.assertRaises(ValueError):
            build_command("xmrig", "pool.example:3333", "4" + "A" * 94,
                          ( __import__("os").cpu_count() or 1) + 1)


if __name__ == "__main__":
    unittest.main()
