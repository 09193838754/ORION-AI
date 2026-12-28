# AEGIS XMRig supervised backend

AEGIS deliberately delegates the production RandomX/Stratum protocol to the established XMRig implementation rather than pretending its local scanner is a complete pool miner.

## Start on hardware you own or are authorized to use

Install a trusted XMRig build from the official project release first. Then run:

```bash
python -m aegis_miner.xmrig_launcher --pool stratum+ssl://POOL_HOST:PORT --wallet YOUR_MONERO_PRIMARY_ADDRESS --threads 1 --max-cpu-percent 40
```

Replace the pool endpoint with one selected and verified by the operator. Keep TLS enabled when the pool supports it. Do not share private keys or seed phrases; a public mining address is sufficient.

The launcher:
- invokes XMRig without a shell;
- limits threads to the detected CPU count;
- applies XMRig's CPU thread-use hint;
- never downloads a miner or starts on import;
- prints no wallet address and stores no credentials.

XMRig owns live job reception, RandomX hashing, share submission and accepted/rejected responses. AEGIS does not claim mining revenue until pool acceptance and a verifiable payout are observed.

## Important limits

This is not a cloud-hashrate generator. It uses the actual local CPU and can heat or drain a phone quickly. Begin with one thread and a conservative CPU hint; stop if the device heats, throttles, or becomes unstable. Do not run on GitHub Actions, Colab, or third-party devices without explicit authorization. A phone may earn negligible amounts and may not be economically viable.
