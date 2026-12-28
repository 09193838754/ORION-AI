# AEGIS Adaptive Intelligence Layer v1

## Purpose
A small, transparent online-learning layer that tunes CPU worker configurations from
measured benchmark outcomes. It uses an upper-confidence-bound (UCB1) bandit to balance
exploration of untested configurations with exploitation of configurations that have
shown better throughput per watt.

This is practical machine learning / online optimization, not a claim that an LLM can
predict cryptographic nonces or improve SHA-256 probability. AI does not replace hash
computation and cannot create hash power.

## Data flow
1. The native worker is benchmarked manually on hardware where mining is explicitly allowed.
2. The operator records measured H/s, average watts, temperature, and (when available)
   rejected-share ratio.
3. The advisor scores throughput-per-watt, applies thermal/rejection penalties, and
   recommends the next configuration to test.
4. The economics helper calculates net-before-other-costs from observed revenue and
   measured energy use. It never substitutes estimated revenue for a verified payout.

## Safety
- Advisory only: no process launch, pool connection, wallet, payout, remote control, or
  automatic hardware setting changes.
- A hard temperature threshold or excessive rejected-share ratio sets
  `safety_stop_recommended`.
- Never use Colab or GitHub Actions as mining workers. Their role here is validation only.
- Only benchmark on hardware and compute providers that expressly permit mining.

## Next stages
- Add signed, versioned benchmark records and reproducible device profiles.
- Add an optional separately configured LLM explanation adapter (no secrets in repository).
- Add pool accounting import after selecting a coin/protocol and verifying provider terms.
- Keep all execution operator-controlled and disabled by default.
