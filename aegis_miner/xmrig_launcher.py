"""Launch XMRig only after an operator-supplied profitability preflight."""
from __future__ import annotations
import argparse, os, re, shutil, subprocess
from decimal import Decimal
from urllib.parse import urlsplit
from aegis_miner.profitability import ProfitabilityInput, estimate

def validate_pool(value: str) -> str:
    if not isinstance(value,str) or not value or any(c.isspace() for c in value): raise ValueError("pool must be host:port or stratum+tcp(s)://host:port")
    parsed=urlsplit(value if "://" in value else "stratum+tcp://"+value)
    if parsed.scheme not in {"stratum+tcp","stratum+ssl","stratum+tls"}: raise ValueError("unsupported pool scheme")
    if not parsed.hostname or parsed.port is None or parsed.path not in ("","/"): raise ValueError("pool must contain hostname and valid port only")
    if parsed.username or parsed.password or parsed.query or parsed.fragment: raise ValueError("credentials/query strings are not allowed in pool URL")
    return f"{parsed.hostname}:{parsed.port}"

def build_command(binary: str,pool: str,wallet: str,threads: int,tls: bool=False,max_cpu_percent: int=50)->list[str]:
    if not isinstance(wallet,str) or not re.fullmatch(r"[A-Za-z0-9]{50,120}",wallet): raise ValueError("wallet address format is invalid")
    if isinstance(threads,bool) or not 1<=threads<=(os.cpu_count() or 1): raise ValueError("threads must be within this device's CPU count")
    if isinstance(max_cpu_percent,bool) or not 1<=max_cpu_percent<=100: raise ValueError("max_cpu_percent must be between 1 and 100")
    endpoint=validate_pool(pool)
    cmd=[binary,"--algo=rx/0","--coin=monero","--url="+endpoint,"--user="+wallet,"--pass=x",
         "--threads="+str(threads),"--cpu-max-threads-hint="+str(max_cpu_percent),"--print-time=30","--no-color"]
    if tls or pool.startswith(("stratum+ssl://","stratum+tls://")): cmd.append("--tls")
    return cmd

def main()->int:
    p=argparse.ArgumentParser(description="AEGIS profitability-gated XMRig launcher")
    p.add_argument("--binary",default=os.environ.get("AEGIS_XMRIG","xmrig")); p.add_argument("--pool",default=os.environ.get("AEGIS_POOL"))
    p.add_argument("--wallet",default=os.environ.get("AEGIS_WALLET")); p.add_argument("--threads",type=int,default=1)
    p.add_argument("--max-cpu-percent",type=int,default=50,help="XMRig tuning hint only; not a hard CPU cap"); p.add_argument("--tls",action="store_true")
    p.add_argument("--hashrate-hs",type=Decimal,required=True,help="measured RandomX hashrate on this exact device")
    p.add_argument("--power-watts",type=Decimal,required=True,help="measured whole-device wall power")
    p.add_argument("--electricity-usd-kwh",type=Decimal,required=True); p.add_argument("--xmr-price-usd",type=Decimal,required=True)
    p.add_argument("--network-difficulty",type=Decimal,required=True); p.add_argument("--block-reward-xmr",type=Decimal,default=Decimal("0.6"))
    p.add_argument("--pool-fee-percent",type=Decimal,default=Decimal("1")); p.add_argument("--other-cost-usd-day",type=Decimal,default=Decimal("0"))
    p.add_argument("--uptime-percent",type=Decimal,default=Decimal("100")); p.add_argument("--minimum-profit-usd-day",type=Decimal,default=Decimal("0.05"))
    a=p.parse_args()
    if not a.pool or not a.wallet: p.error("provide --pool and --wallet (or AEGIS_POOL and AEGIS_WALLET)")
    try:
        data=ProfitabilityInput(a.hashrate_hs,a.power_watts,a.electricity_usd_kwh,a.xmr_price_usd,a.network_difficulty,
            a.block_reward_xmr,a.pool_fee_percent,a.other_cost_usd_day,a.uptime_percent)
        r=estimate(data,a.minimum_profit_usd_day)
    except ValueError as exc: p.error("profitability preflight rejected inputs: "+str(exc))
    print("AEGIS estimated XMR/day:",r.expected_xmr_day); print("AEGIS estimated net USD/day:",r.net_usd_day)
    print("AEGIS break-even electricity USD/kWh:",r.break_even_electricity_usd_kwh)
    if not r.profitable: p.error("profitability gate BLOCKED launch: net estimate does not exceed minimum threshold")
    print("WARNING: inputs are manual estimates; refresh price/difficulty/reward and measure wall power before launch.")
    print("WARNING: --max-cpu-percent is a tuning hint, not a hard CPU cap.")
    binary=shutil.which(a.binary) if os.path.sep not in a.binary else a.binary
    if not binary or not os.path.isfile(binary): p.error("XMRig executable not found; install a trusted official XMRig build first")
    try: cmd=build_command(binary,a.pool,a.wallet,a.threads,a.tls,a.max_cpu_percent)
    except ValueError as exc: p.error(str(exc))
    print("AEGIS: launching on explicitly authorized hardware and pool; monitor XMRig accepted/rejected shares.")
    try: return subprocess.call(cmd)
    except KeyboardInterrupt: return 130

if __name__=="__main__": raise SystemExit(main())
