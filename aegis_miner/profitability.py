"""Conservative, input-driven RandomX mining profitability preflight."""
from __future__ import annotations
import argparse, json
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

D = Decimal
SECONDS_PER_DAY = D("86400")

def _positive(name: str, value: Any, *, allow_zero: bool = False) -> Decimal:
    try:
        result = D(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{name} must be a valid decimal")
    if not result.is_finite() or (result < 0 if allow_zero else result <= 0):
        qualifier = "non-negative" if allow_zero else "positive"
        raise ValueError(f"{name} must be finite and {qualifier}")
    return result

@dataclass(frozen=True)
class ProfitabilityInput:
    hashrate_hs: Decimal
    power_watts: Decimal
    electricity_usd_kwh: Decimal
    xmr_price_usd: Decimal
    network_difficulty: Decimal
    block_reward_xmr: Decimal = D("0.6")
    pool_fee_percent: Decimal = D("1")
    other_cost_usd_day: Decimal = D("0")
    uptime_percent: Decimal = D("100")

@dataclass(frozen=True)
class ProfitabilityResult:
    expected_xmr_day: Decimal
    gross_usd_day: Decimal
    pool_fee_usd_day: Decimal
    electricity_usd_day: Decimal
    other_cost_usd_day: Decimal
    net_usd_day: Decimal
    net_usd_month_30d: Decimal
    break_even_electricity_usd_kwh: Decimal
    profitable: bool
    warning: str

def estimate(data: ProfitabilityInput, minimum_profit_usd_day: Decimal = D("0")) -> ProfitabilityResult:
    hashrate = _positive("hashrate_hs", data.hashrate_hs)
    watts = _positive("power_watts", data.power_watts, allow_zero=True)
    electricity = _positive("electricity_usd_kwh", data.electricity_usd_kwh, allow_zero=True)
    price = _positive("xmr_price_usd", data.xmr_price_usd)
    difficulty = _positive("network_difficulty", data.network_difficulty)
    reward = _positive("block_reward_xmr", data.block_reward_xmr)
    pool_fee = _positive("pool_fee_percent", data.pool_fee_percent, allow_zero=True)
    other_cost = _positive("other_cost_usd_day", data.other_cost_usd_day, allow_zero=True)
    uptime = _positive("uptime_percent", data.uptime_percent)
    threshold = _positive("minimum_profit_usd_day", minimum_profit_usd_day, allow_zero=True)
    if pool_fee > 100: raise ValueError("pool_fee_percent cannot exceed 100")
    if uptime > 100: raise ValueError("uptime_percent cannot exceed 100")
    uptime_factor = uptime / 100
    expected_xmr = reward * SECONDS_PER_DAY * (hashrate / difficulty) * uptime_factor
    gross = expected_xmr * price
    pool_cost = gross * pool_fee / 100
    electricity_cost = (watts / 1000) * 24 * electricity * uptime_factor
    net = gross - pool_cost - electricity_cost - other_cost
    active_power_cost_per_kwh = (watts / 1000) * 24 * uptime_factor
    break_even = D("0") if active_power_cost_per_kwh == 0 else (gross - pool_cost - other_cost) / active_power_cost_per_kwh
    return ProfitabilityResult(expected_xmr, gross, pool_cost, electricity_cost, other_cost, net, net * 30,
        break_even, net > threshold,
        "Estimate only: refresh market/network inputs and measure whole-device wall power; actual shares, pool luck, downtime and payout thresholds change results.")

def main() -> int:
    parser = argparse.ArgumentParser(description="AEGIS RandomX profitability preflight (no mining)")
    parser.add_argument("--hashrate-hs", type=Decimal, required=True)
    parser.add_argument("--power-watts", type=Decimal, required=True)
    parser.add_argument("--electricity-usd-kwh", type=Decimal, required=True)
    parser.add_argument("--xmr-price-usd", type=Decimal, required=True)
    parser.add_argument("--network-difficulty", type=Decimal, required=True)
    parser.add_argument("--block-reward-xmr", type=Decimal, default=D("0.6"))
    parser.add_argument("--pool-fee-percent", type=Decimal, default=D("1"))
    parser.add_argument("--other-cost-usd-day", type=Decimal, default=D("0"))
    parser.add_argument("--uptime-percent", type=Decimal, default=D("100"))
    parser.add_argument("--minimum-profit-usd-day", type=Decimal, default=D("0"))
    a = parser.parse_args()
    data = ProfitabilityInput(a.hashrate_hs,a.power_watts,a.electricity_usd_kwh,a.xmr_price_usd,a.network_difficulty,
        a.block_reward_xmr,a.pool_fee_percent,a.other_cost_usd_day,a.uptime_percent)
    try: result = estimate(data,a.minimum_profit_usd_day)
    except ValueError as exc: parser.error(str(exc))
    print(json.dumps({k: str(v) if isinstance(v,Decimal) else v for k,v in asdict(result).items()},indent=2))
    return 0 if result.profitable else 2

if __name__ == "__main__": raise SystemExit(main())
