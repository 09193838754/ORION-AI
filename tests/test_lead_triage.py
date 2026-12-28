import unittest
import json
from pathlib import Path

from lead_triage import TriageError, triage_candidate_leads

A = "0x" + "a" * 40
B = "0x" + "b" * 40
BASE = {
    "status": "CONTRACT_RECIPIENT_REVIEW_LEAD",
    "recipient_contract": A,
    "amount_raw": "1000000",
    "tx_hash": "0x" + "1" * 64,
    "ownership_proven": False,
}

def registry(address=A):
    return [{
        "chain_id": 42161,
        "address": address,
        "name": "Example Protocol",
        "category": "DEX",
        "source_url": "https://example.org/contracts",
        "checked_on": "2026-12-28",
        "source_sha256": "a" * 64,
    }]


class LeadTriageTests(unittest.TestCase):
    def test_zero_value_is_excluded_from_financial_queue(self):
        result = triage_candidate_leads([dict(BASE, amount_raw="0")], 42161)
        self.assertEqual(result["financial_review_lead_count"], 0)
        self.assertEqual(result["zero_value_excluded_count"], 1)
        self.assertEqual(result["zero_value_excluded"][0]["triage_status"], "ZERO_VALUE_EXCLUDED")

    def test_known_contract_is_labeled_not_cleared(self):
        result = triage_candidate_leads([BASE], 42161, registry())
        lead = result["known_contract_excluded"][0]
        self.assertEqual(lead["triage_status"], "KNOWN_PROTOCOL_EXCLUDED")
        self.assertEqual(lead["known_contract"]["name"], "Example Protocol")
        self.assertFalse(lead["financial_review_eligible"])
        self.assertFalse(lead["ownership_proven"])
        self.assertFalse(lead["recoverability_proven"])
        self.assertFalse(lead["company_entitlement_proven"])

    def test_unknown_contract_remains_manual_review(self):
        result = triage_candidate_leads([dict(BASE, recipient_contract=B)], 42161, registry())
        lead = result["financial_review_leads"][0]
        self.assertEqual(lead["triage_status"], "UNCLASSIFIED_CONTRACT_REVIEW")
        self.assertIsNone(lead["known_contract"])

    def test_registry_is_chain_specific(self):
        result = triage_candidate_leads([BASE], 10, registry())
        self.assertEqual(result["financial_review_leads"][0]["triage_status"],
                         "UNCLASSIFIED_CONTRACT_REVIEW")

    def test_malformed_lead_is_separated(self):
        result = triage_candidate_leads([dict(BASE, amount_raw="not-a-number")], 42161)
        self.assertEqual(result["malformed_count"], 1)
        self.assertEqual(result["financial_review_lead_count"], 0)

    def test_negative_amount_is_not_retained(self):
        result = triage_candidate_leads([dict(BASE, amount_raw="-1")], 42161)
        self.assertEqual(result["malformed_count"], 1)

    def test_http_registry_source_is_rejected(self):
        item = registry()[0]
        item["source_url"] = "http://example.org/contracts"
        with self.assertRaises(TriageError):
            triage_candidate_leads([BASE], 42161, [item])

    def test_invalid_calendar_date_is_rejected(self):
        item = registry()[0]
        item["checked_on"] = "2026-99-99"
        with self.assertRaises(TriageError):
            triage_candidate_leads([BASE], 42161, [item])

    def test_duplicate_chain_address_is_rejected(self):
        with self.assertRaises(TriageError):
            triage_candidate_leads([BASE], 42161, registry() * 2)

    def test_registry_requires_sha256(self):
        item = registry()[0]
        item["source_sha256"] = "bad"
        with self.assertRaises(TriageError):
            triage_candidate_leads([BASE], 42161, [item])

    def test_bad_address_is_reported_as_malformed(self):
        result = triage_candidate_leads([dict(BASE, recipient_contract="0x123")], 42161)
        self.assertEqual(result["malformed_count"], 1)

    def test_zero_value_never_claims_entitlement(self):
        result = triage_candidate_leads([dict(BASE, amount_raw="0")], 42161)
        lead = result["zero_value_excluded"][0]
        self.assertFalse(lead["company_entitlement_proven"])


    def test_pr19_known_arbitrum_protocols_are_excluded_but_auditable(self):
        registry_path = Path(__file__).resolve().parents[1] / "data" / "known_contracts_arbitrum.json"
        payload = json.loads(registry_path.read_text(encoding="utf-8"))
        leads = [
            dict(BASE, recipient_contract="0xc6962004f452be9203591991d15f6b388e09e8d0"),
            dict(BASE, recipient_contract="0x2df1c51e09aecf9cacb7bc98cb1742757f163df7"),
            dict(BASE, recipient_contract=B),
        ]
        result = triage_candidate_leads(leads, 42161, payload["contracts"])
        self.assertEqual(result["known_contract_excluded_count"], 2)
        self.assertEqual(result["financial_review_lead_count"], 1)
        self.assertEqual(
            {x["recipient_contract"].lower() for x in result["known_contract_excluded"]},
            {
                "0xc6962004f452be9203591991d15f6b388e09e8d0",
                "0x2df1c51e09aecf9cacb7bc98cb1742757f163df7",
            },
        )
        self.assertTrue(all(x["triage_status"] == "KNOWN_PROTOCOL_EXCLUDED"
                            for x in result["known_contract_excluded"]))
        self.assertTrue(all(x["financial_review_eligible"] is False
                            for x in result["known_contract_excluded"]))
        self.assertFalse(any(x["ownership_proven"] or x["company_entitlement_proven"]
                             for x in result["known_contract_excluded"]))
        self.assertEqual(result["financial_review_leads"][0]["recipient_contract"], B)


if __name__ == "__main__":
    unittest.main()
