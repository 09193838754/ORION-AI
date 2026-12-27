import unittest
from rpc_verifier import verify_receipts, RPCError, TRANSFER_TOPIC


TX="0x"+"a"*64
TOKEN="0x"+"1"*40
RECIPIENT="0x"+"2"*40
TOPIC_TO="0x"+"0"*24+RECIPIENT[2:]


def receipt():
    return {"transactionHash":TX,"status":"0x1","blockNumber":"0x10","logs":[{
        "address":TOKEN,"topics":[TRANSFER_TOPIC,"0x"+"0"*64,TOPIC_TO],"data":"0xf4240"
    }]}


class RPCVerifierTests(unittest.TestCase):
    def call_ok(self, url, method, params):
        if method=="eth_chainId": return "0xa4b1"
        return receipt()

    def test_exact_transfer_is_verified(self):
        row={"tx_hash":TX,"token_address":TOKEN,"recipient":RECIPIENT,"amount_raw":"1000000"}
        report=verify_receipts([row],"https://rpc.example",self.call_ok)
        self.assertEqual(report["counts"]["VERIFIED_ONCHAIN"],1)
        self.assertTrue(report["read_only"])
        self.assertFalse(report["transaction_submitted"])

    def test_wrong_amount_is_mismatch(self):
        row={"tx_hash":TX,"token_address":TOKEN,"recipient":RECIPIENT,"amount_raw":"7"}
        report=verify_receipts([row],"https://rpc.example",self.call_ok)
        self.assertEqual(report["counts"]["MISMATCH_ONCHAIN"],1)

    def test_wrong_chain_is_rejected(self):
        def wrong(url, method, params):
            return "0x1"
        with self.assertRaises(RPCError):
            verify_receipts([],"https://rpc.example",wrong)

    def test_configured_evm_chain_is_supported(self):
        def polygon(url, method, params):
            if method == "eth_chainId": return "0x89"
            return receipt()
        row={"tx_hash":TX,"token_address":TOKEN,"recipient":RECIPIENT,"amount_raw":"1000000"}
        report=verify_receipts([row],"https://polygon-rpc.example",polygon,expected_chain_id=137)
        self.assertEqual(report["chain_id"],137)
        self.assertEqual(report["network"],"EVM chain 137")
        self.assertEqual(report["counts"]["VERIFIED_ONCHAIN"],1)

    def test_bad_hash_is_not_evaluable(self):
        row={"tx_hash":"bad","token_address":TOKEN,"recipient":RECIPIENT,"amount_raw":"1"}
        report=verify_receipts([row],"https://rpc.example",self.call_ok)
        self.assertEqual(report["counts"]["NOT_EVALUABLE"],1)

    def test_missing_receipt_is_unknown(self):
        def missing(url, method, params):
            return "0xa4b1" if method=="eth_chainId" else None
        row={"tx_hash":TX,"token_address":TOKEN,"recipient":RECIPIENT,"amount_raw":"1"}
        report=verify_receipts([row],"https://rpc.example",missing)
        self.assertEqual(report["counts"]["UNKNOWN"],1)


if __name__=="__main__":
    unittest.main()
