# Prepaid service-fee execution gate

## Required order
1. Create a quote/intent with a unique job ID, chain, asset, treasury recipient, exact amount, and expiry.
2. Show the service fee separately from the network gas estimate. The sender still pays Arbitrum network gas in ETH; AEGIS service fee is not Arbitrum gas.
3. Obtain explicit user consent to the quote and refund terms.
4. Verify fee payment on-chain through a trusted independent verifier. Match chain, asset contract, treasury address, exact job ID, amount, successful receipt, and confirmation threshold.
5. Only then may a separately approved transaction executor accept the job.
6. Verify transaction inclusion/outcome independently and apply disclosed refund terms if execution is not completed.

## Current implementation boundary
The prepaid policy module implements authorization only. It does not generate payment addresses, issue on-chain invoices, watch the chain, store spent payment hashes, transfer funds, or submit user transactions. Production requires persistent storage, trusted Arbitrum payment verification, treasury address, supported token contract, refund mechanism, and a separately reviewed executor.

## Important
Never ask users for seed phrases or private keys. Never treat a screenshot or client-supplied paid flag as proof. Do not accept the same payment transaction for multiple intents; enforce unique tx-hash/intent constraints in persistent storage.
