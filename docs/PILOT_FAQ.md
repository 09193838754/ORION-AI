# AEGIS ProofFlow — Pilot FAQ

## Is this an audit?
No. It is a read-only evidence-reconciliation workpaper to assist a human reviewer. It is not an audit, assurance opinion, legal opinion, or fraud finding.

## Does VERIFIED mean the payment was authorized?
No. In CSV reconciliation it means the supplied fields match under deterministic rules. Governance legitimacy must be assessed separately.

## Does the on-chain verifier prove a payment was legitimate?
No. It checks a successful transaction receipt and an exact ERC-20 Transfer event for the supplied token, recipient, and amount. It does not prove payer identity or governance authorization.

## Which networks are supported?
The first commercial pilot is scoped to Arbitrum One (42161). The separate receipt verifier can be configured for other EVM networks with a compatible JSON-RPC endpoint, but each additional network must be agreed and tested before inclusion in a customer scope.

## What data is required?
Sanitized CSV or JSON exports of authorizations and receipts. The exact columns are agreed in the fit check. Do not send personal data, wallet secrets, private keys, seed phrases, passwords, or signing credentials.

## Is this a hosted 24/7 service?
No. The current workflow is supervised and manually run. No continuous monitoring or uptime guarantee is offered.

## What does the customer receive?
A JSON report, Markdown reviewer workpaper, exception queue, and SHA-256 fingerprints. Optional on-chain ERC-20 receipt-check results are separately scoped.

## How much does it cost?
The pilot is paid and fixed-scope. A quote is provided after confirming the reporting period, network, input format, and acceptance criteria. No fee is agreed until both parties accept it in writing.

## How is payment made?
USDC on a mutually agreed supported network, with payment instructions provided after written scope and quote acceptance. No wallet address is embedded in public collateral.

## Is a result or savings guaranteed?
No. The pilot provides structured evidence and exception identification from supplied inputs. It does not guarantee savings, detect every error, or replace human review.
