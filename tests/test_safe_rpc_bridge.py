import unittest
from safe_rpc_bridge import normalize_safe_transfers
SAFE="0x"+"1"*40; TX="0x"+"a"*64; TOKEN="0x"+"2"*40; SENDER="0x"+"3"*40; RECIPIENT="0x"+"4"*40
def snapshot(records):
    return {"source":{"provider":"Safe Transaction Service","chain_id":42161,"network":"Arbitrum One"},"safe_address":SAFE,"records":records}
def auth(**updates):
    row={"authorization_id":"A-1","tx_hash":TX,"chain_id":"42161","token_address":TOKEN,"recipient":RECIPIENT,"amount_raw":"1000000"}; row.update(updates); return row
def transfer(**updates):
    row={"type":"ERC20","tokenAddress":TOKEN,"from":SENDER,"to":RECIPIENT,"value":"1000000","transactionHash":TX}; row.update(updates); return row
class SafeRPCBridgeTests(unittest.TestCase):
    def test_exact_authorized_transfer_becomes_rpc_claim(self):
        r=normalize_safe_transfers(snapshot([{"transactionHash":TX,"transfers":[transfer()]}]),[auth()])
        self.assertEqual(len(r["claims_ready_for_dual_rpc"]),1); self.assertEqual(r["claims_ready_for_dual_rpc"][0]["amount_raw"],"1000000")
    def test_transfer_mismatch_is_exception_not_claim(self):
        r=normalize_safe_transfers(snapshot([{"transactionHash":TX,"transfers":[transfer(value="7")]}]),[auth()])
        self.assertEqual(r["exceptions"][0]["status"],"SAFE_AUTHORIZATION_MISMATCH"); self.assertEqual(r["claims_ready_for_dual_rpc"],[])
    def test_orphan_transfer_is_not_claim(self):
        r=normalize_safe_transfers(snapshot([{"transactionHash":TX,"transfers":[transfer()]}]),[])
        self.assertEqual(r["exceptions"][0]["status"],"ORPHAN_TRANSFER")
    def test_duplicate_authorization_is_ambiguous(self):
        r=normalize_safe_transfers(snapshot([{"transactionHash":TX,"transfers":[transfer()]}]),[auth(),auth(authorization_id="A-2")])
        self.assertEqual(r["exceptions"][0]["status"],"AMBIGUOUS_AUTHORIZATION")
    def test_unsupported_transfer_type_is_excluded(self):
        r=normalize_safe_transfers(snapshot([{"transactionHash":TX,"transfers":[transfer(type="ETHER")]}]),[auth()])
        self.assertEqual(r["exceptions"][0]["status"],"UNSUPPORTED_TRANSFER_TYPE"); self.assertEqual(r["claims_ready_for_dual_rpc"],[])

    def test_documented_flat_safe_v2_ethereum_transfer_becomes_claim(self):
        flat = {"tx_type":"ETHEREUM_TRANSACTION","type":"ERC20","transactionHash":TX,
                "tokenAddress":TOKEN,"from":SENDER,"to":RECIPIENT,"value":"1000000"}
        r=normalize_safe_transfers(snapshot([flat]),[auth()])
        self.assertEqual(len(r["claims_ready_for_dual_rpc"]),1)
        self.assertEqual(r["claims_ready_for_dual_rpc"][0]["safe_record_layout"],"flat")

    def test_flat_native_transfer_is_not_claim(self):
        flat = {"tx_type":"ETHEREUM_TRANSACTION","type":"ETHER","transactionHash":TX,
                "from":SENDER,"to":RECIPIENT,"value":"1000000"}
        r=normalize_safe_transfers(snapshot([flat]),[auth()])
        self.assertEqual(r["exceptions"][0]["status"],"UNSUPPORTED_TRANSFER_TYPE")
        self.assertEqual(r["claims_ready_for_dual_rpc"],[])

    def test_non_transfer_multisig_record_is_not_misread_as_transfer(self):
        row={"tx_type":"MULTISIG_TRANSACTION","transactionHash":TX}
        r=normalize_safe_transfers(snapshot([row]),[auth()])
        self.assertEqual(r["exceptions"][0]["status"],"NO_TRANSFER_DETAILS")

    def test_wrong_chain_snapshot_rejected(self):
        bad=snapshot([]); bad["source"]["chain_id"]=1
        with self.assertRaises(ValueError): normalize_safe_transfers(bad,[auth()])
if __name__=="__main__": unittest.main()
