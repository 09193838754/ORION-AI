import unittest
from unittest.mock import patch

from lostasset_intelligence import (
    CandidateError,
    TRANSFER_TOPIC,
    analyze_candidate,
)

TX = "0x" + "1" * 64
TOKEN = "0x" + "a" * 40
RECIPIENT = "0x" + "b" * 40
FROM = "0x" + "c" * 40
CANDIDATE = {
    "chain_id": 42161,
    "tx_hash": TX,
    "token_address": TOKEN,
    "recipient": RECIPIENT,
    "amount_raw": "2500000",
}
LOG = {
    "address": TOKEN,
    "topics": [
        TRANSFER_TOPIC,
        "0x" + FROM[2:].rjust(64, "0"),
        "0x" + RECIPIENT[2:].rjust(64, "0"),
    ],
    "data": hex(2500000),
}


class LostAssetIntelligenceTests(unittest.TestCase):
    @patch("lostasset_intelligence.rpc_call")
    def test_exact_transfer_is_only_a_lead_not_ownership_proof(self, rpc):
        rpc.side_effect = ["0xa4b1", {
            "status": "0x1", "blockNumber": "0x64", "blockHash": "0x" + "d" * 64,
            "logs": [LOG],
        }, "0x70"]
        result = analyze_candidate(CANDIDATE, "https://rpc.example", 12)
        self.assertEqual(result["status"], "EVIDENCE_MATCHED_NEEDS_OWNERSHIP_REVIEW")
        self.assertFalse(result["ownership_proven"])
        self.assertFalse(result["company_entitlement_proven"])
        self.assertEqual(result["confirmations"], 13)

    @patch("lostasset_intelligence.rpc_call")
    def test_chain_mismatch_is_not_matched(self, rpc):
        rpc.return_value = "0x1"
        result = analyze_candidate(CANDIDATE, "https://rpc.example")
        self.assertEqual(result["reason"], "CHAIN_ID_MISMATCH")
        self.assertFalse(result["company_entitlement_proven"])

    @patch("lostasset_intelligence.rpc_call")
    def test_missing_receipt_is_not_matched(self, rpc):
        rpc.side_effect = ["0xa4b1", None]
        result = analyze_candidate(CANDIDATE, "https://rpc.example")
        self.assertEqual(result["reason"], "RECEIPT_NOT_FOUND")

    @patch("lostasset_intelligence.rpc_call")
    def test_wrong_recipient_or_amount_does_not_match(self, rpc):
        wrong = dict(LOG, data=hex(99))
        rpc.side_effect = ["0xa4b1", {
            "status": "0x1", "blockNumber": "0x64", "logs": [wrong],
        }]
        result = analyze_candidate(CANDIDATE, "https://rpc.example")
        self.assertEqual(result["reason"], "NO_EXACT_ERC20_TRANSFER_MATCH")


    @patch("lostasset_intelligence.rpc_call")
    def test_bounded_discovery_flags_contract_recipient_as_review_only(self, rpc):
        topic_to = "0x" + RECIPIENT[2:].rjust(64, "0")
        event = {
            "address": TOKEN,
            "topics": [TRANSFER_TOPIC, "0x" + FROM[2:].rjust(64, "0"), topic_to],
            "data": "0x" + format(2500000, "064x"), "transactionHash": TX,
            "blockNumber": "0x65", "logIndex": "0x0",
        }
        rpc.side_effect = ["0xa4b1", [event], "0x60006000"]
        from lostasset_intelligence import discover_contract_receipts
        result = discover_contract_receipts("https://rpc.example", 42161, 100, 110, [TOKEN])
        self.assertEqual(len(result["candidate_leads"]), 1)
        lead = result["candidate_leads"][0]
        self.assertEqual(lead["status"], "CONTRACT_RECIPIENT_REVIEW_LEAD")
        self.assertFalse(lead["ownership_proven"])
        self.assertFalse(lead["recoverability_proven"])
        self.assertFalse(lead["company_entitlement_proven"])

    @patch("lostasset_intelligence.rpc_call")
    def test_bounded_discovery_rejects_log_from_unrequested_token(self, rpc):
        from lostasset_intelligence import discover_contract_receipts
        event = {
            "address": "0x" + "e" * 40,
            "topics": [TRANSFER_TOPIC, "0x" + FROM[2:].rjust(64, "0"),
                       "0x" + RECIPIENT[2:].rjust(64, "0")],
            "data": "0x" + format(2500000, "064x"), "transactionHash": TX,
            "blockNumber": "0x65", "logIndex": "0x0",
        }
        rpc.side_effect = ["0xa4b1", [event]]
        result = discover_contract_receipts("https://rpc.example", 42161, 100, 110, [TOKEN])
        self.assertEqual(result["candidate_leads"], [])
        self.assertEqual(rpc.call_count, 2)

    @patch("lostasset_intelligence.rpc_call")
    def test_bounded_discovery_rejects_non_transfer_topic(self, rpc):
        from lostasset_intelligence import discover_contract_receipts
        event = {
            "address": TOKEN,
            "topics": ["0x" + "f" * 64, "0x" + FROM[2:].rjust(64, "0"),
                       "0x" + RECIPIENT[2:].rjust(64, "0")],
            "data": "0x" + format(2500000, "064x"), "transactionHash": TX,
            "blockNumber": "0x65", "logIndex": "0x0",
        }
        rpc.side_effect = ["0xa4b1", [event]]
        result = discover_contract_receipts("https://rpc.example", 42161, 100, 110, [TOKEN])
        self.assertEqual(result["candidate_leads"], [])
        self.assertEqual(rpc.call_count, 2)


    @patch("lostasset_intelligence.discover_contract_receipts")
    def test_multi_network_config_keeps_network_results_separate(self, scan):
        from lostasset_intelligence import scan_network_config
        scan.side_effect = [
            {"chain_id": 42161, "candidate_leads": [], "from_block": 1, "to_block": 2},
            {"chain_id": 137, "candidate_leads": [], "from_block": 5, "to_block": 6},
        ]
        config = {
            "token_registry": [
                {"chain_id": 42161, "address": TOKEN, "symbol": "TEST",
                 "decimals": 6, "source_url": "https://token-list.example/arbitrum",
                 "checked_on": "2026-12-28", "approved": True, "source_sha256": "a" * 64},
                {"chain_id": 137, "address": TOKEN, "symbol": "TEST",
                 "decimals": 6, "source_url": "https://token-list.example/polygon",
                 "checked_on": "2026-12-28", "approved": True, "source_sha256": "a" * 64},
            ],
            "networks": [
                {"chain_id": 42161, "rpc_url": "https://rpc-one.example",
                 "from_block": 1, "to_block": 2, "token_addresses": [TOKEN]},
                {"chain_id": 137, "rpc_url": "https://rpc-two.example",
                 "from_block": 5, "to_block": 6, "token_addresses": [TOKEN]},
            ]
        }
        result = scan_network_config(config)
        self.assertEqual(result["network_count"], 2)
        self.assertEqual([x["chain_id"] for x in result["network_results"]], [42161, 137])
        self.assertNotIn("rpc_url", str(result))

    def test_multi_network_config_rejects_duplicate_chain_ids(self):
        from lostasset_intelligence import scan_network_config
        item = {"chain_id": 42161, "rpc_url": "https://rpc.example",
                "from_block": 1, "to_block": 2, "token_addresses": [TOKEN]}
        registry = [{"chain_id": 42161, "address": TOKEN, "symbol": "TEST",
                     "decimals": 6, "source_url": "https://tokens.example/list",
                     "checked_on": "2026-12-28", "approved": True, "source_sha256": "a" * 64}]
        with self.assertRaises(CandidateError):
            scan_network_config({"token_registry": registry, "networks": [item, dict(item)]})

    def test_multi_network_config_limits_network_count(self):
        from lostasset_intelligence import scan_network_config
        item = {"chain_id": 42161, "rpc_url": "https://rpc.example",
                "from_block": 1, "to_block": 2, "token_addresses": [TOKEN]}
        registry = [{"chain_id": n, "address": TOKEN, "symbol": "TEST",
                     "decimals": 6, "source_url": "https://tokens.example/list",
                     "checked_on": "2026-12-28", "approved": True, "source_sha256": "a" * 64} for n in range(1, 7)]
        with self.assertRaises(CandidateError):
            scan_network_config({"token_registry": registry,
                                 "networks": [dict(item, chain_id=n) for n in range(1, 7)]})


    def test_multi_network_scan_blocks_unregistered_token(self):
        from lostasset_intelligence import scan_network_config
        item = {"chain_id": 42161, "rpc_url": "https://rpc.example",
                "from_block": 1, "to_block": 2, "token_addresses": [TOKEN]}
        result = scan_network_config({"token_registry": [{
            "chain_id": 42161, "address": "0x" + "e" * 40, "symbol": "OTHER",
            "decimals": 18, "source_url": "https://tokens.example/list",
            "checked_on": "2026-12-28", "approved": True, "source_sha256": "a" * 64
        }], "networks": [item]})
        self.assertEqual(result["network_results"][0]["status"], "SCAN_BLOCKED_UNREGISTERED_TOKEN")

    def test_token_registry_rejects_unapproved_token(self):
        from lostasset_intelligence import validate_token_registry
        with self.assertRaises(CandidateError):
            validate_token_registry({"token_registry": [{
                "chain_id": 42161, "address": TOKEN, "symbol": "TEST",
                "decimals": 6, "source_url": "https://tokens.example/list",
                "checked_on": "2026-12-28", "approved": False,
                "source_sha256": "a" * 64
            }]})

    def test_token_registry_rejects_invalid_source_digest(self):
        from lostasset_intelligence import validate_token_registry
        with self.assertRaises(CandidateError):
            validate_token_registry({"token_registry": [{
                "chain_id": 42161, "address": TOKEN, "symbol": "TEST",
                "decimals": 6, "source_url": "https://tokens.example/list",
                "checked_on": "2026-12-28", "approved": True,
                "source_sha256": "not-a-digest"
            }]})

    def test_token_registry_rejects_non_https_source(self):
        from lostasset_intelligence import validate_token_registry
        with self.assertRaises(CandidateError):
            validate_token_registry({"token_registry": [{
                "chain_id": 42161, "address": TOKEN, "symbol": "TEST",
                "decimals": 6, "source_url": "http://tokens.example/list",
                "checked_on": "2026-12-28", "approved": True, "source_sha256": "a" * 64
            }]})

    def test_bounded_discovery_rejects_too_wide_range(self):
        from lostasset_intelligence import discover_contract_receipts
        with self.assertRaises(CandidateError):
            discover_contract_receipts("https://rpc.example", 42161, 0, 2000, [TOKEN])

    def test_bounded_discovery_rejects_http_rpc(self):
        from lostasset_intelligence import discover_contract_receipts
        with self.assertRaises(CandidateError):
            discover_contract_receipts("http://rpc.example", 42161, 1, 2, [TOKEN])

    def test_rejects_non_https_endpoint(self):
        with self.assertRaises(CandidateError):
            analyze_candidate(CANDIDATE, "http://rpc.example")

    def test_rejects_malformed_hash(self):
        bad = dict(CANDIDATE, tx_hash="0x1234")
        with self.assertRaises(CandidateError):
            analyze_candidate(bad, "https://rpc.example")


if __name__ == "__main__":
    unittest.main()
