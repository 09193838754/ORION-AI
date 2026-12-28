#!/usr/bin/env python3
"""Read-only mining economics engine; never launches mining workers."""
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path

COINS = {
    "ZEC": {"algorithm": "Equihash 200,9", "hardware": "ASIC", "notes": "Competitive Zcash mining generally requires Equihash ASIC hardware."},
    "XMR": {"algorithm": "RandomX", "hardware": "CPU", "notes": "CPU-oriented proof of work; power efficiency is critical."},
    "RVN": {"algorithm": "KawPoW", "hardware": "GPU", "notes": "GPU proof of work; verify current network parameters."},
    "LTC": {"algorithm": "Scrypt", "hardware": "ASIC", "notes": "Competitive Litecoin mining generally requires Scrypt ASIC hardware."},
    "DOGE": {"algorithm": "Scrypt", "hardware": "ASIC", "notes": "Typically merged-mined with Litecoin; verify pool payout terms."},
}
REQUIRED = ("coin","hardware_class","hashrate_hs","network_hashrate_hs","block_reward","blocks_per_day","price_usd","power_w","electricity_usd_kwh","pool_fee_pct")

class InputError(ValueError):
    pass

def _number(record, key, allow_zero=False):
    try: value=float(record[key])
    except (KeyError,TypeError,ValueError): raise InputError(f"{key} must be numeric") from None
    if not math.isfinite(value) or value < 0 or (value == 0 and not allow_zero):
        raise InputError(f"{key} must be {'non-negative' if allow_zero else 'positive'} and finite")
    return value

def evaluate_candidate(record):
    if not isinstance(record,dict): raise InputError("candidate must be an object")
    missing=[k for k in REQUIRED if k not in record]
    if missing: raise InputError("missing fields: "+", ".join(missing))
    coin=str(record["coin"]).upper().strip()
    if coin not in COINS: raise InputError(f"unsupported coin profile: {coin}")
    profile=COINS[coin]
    hardware=str(record["hardware_class"]).upper().strip()
    if hardware != profile["hardware"]:
        return {"coin":coin,"algorithm":profile["algorithm"],"status":"HARDWARE_INCOMPATIBLE","required_hardware":profile["hardware"],"provided_hardware":hardware,"mining_enabled":False}
    hashrate=_number(record,"hashrate_hs")
    network_hashrate=_number(record,"network_hashrate_hs")
    reward=_number(record,"block_reward")
    blocks_day=_number(record,"blocks_per_day")
    price=_number(record,"price_usd",True)
    watts=_number(record,"power_w",True)
    electricity=_number(record,"electricity_usd_kwh",True)
    fee=_number(record,"pool_fee_pct",True)
    if fee>=100: raise InputError("pool_fee_pct must be below 100")
    if hashrate>network_hashrate: raise InputError("local hashrate cannot exceed supplied network hashrate")
    coins_day=(hashrate/network_hashrate)*blocks_day*reward
    gross=coins_day*price
    pool_fee=gross*fee/100
    energy=watts*24/1000
    power_cost=energy*electricity
    net=gross-pool_fee-power_cost
    return {"coin":coin,"algorithm":profile["algorithm"],"hardware_class":hardware,"status":"POSITIVE_ESTIMATE" if net>0 else "NON_POSITIVE_ESTIMATE","expected_coins_per_day":coins_day,"gross_usd_per_day":gross,"pool_fee_usd_per_day":pool_fee,"electricity_kwh_per_day":energy,"electricity_usd_per_day":power_cost,"estimated_net_usd_per_day":net,"assumptions":"All network, reward, price, hashrate and power inputs are operator-supplied estimates.","mining_enabled":False,"profile_notes":profile["notes"]}

def rank_candidates(records):
    if not isinstance(records,list): raise InputError("input JSON must be an array")
    results=[]; errors=[]
    for i,record in enumerate(records):
        try: results.append(evaluate_candidate(record))
        except InputError as exc: errors.append({"index":i,"error":str(exc)})
    ranked=sorted(results,key=lambda x:x.get("estimated_net_usd_per_day",float("-inf")),reverse=True)
    positives=[x for x in ranked if x.get("status")=="POSITIVE_ESTIMATE"]
    return {"product":"AEGIS CloudMine X","mode":"READ_ONLY_ECONOMIC_ANALYSIS","mining_execution_enabled":False,"candidate_count":len(records),"valid_result_count":len(results),"input_error_count":len(errors),"ranked_candidates":ranked,"input_errors":errors,"best_positive_estimate":positives[0] if positives else None,"limitations":["Estimate only; not a mining result or guaranteed profit.","Free GitHub Actions and free Colab are not persistent mining infrastructure and must not be used to bypass acceptable-use limits.","Network hashrate, difficulty, rewards, prices, pool fees and electricity costs change.","No hardware, pool, wallet, payout or cloud account is accessed.","Use independently verified current inputs and authorized compute."]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",required=True); parser.add_argument("--out",default="cloudmine-report.json")
    args=parser.parse_args()
    try:
        payload=json.loads(Path(args.input).read_text(encoding="utf-8"))
        report=rank_candidates(payload)
    except (OSError,json.JSONDecodeError,InputError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); return 2
    Path(args.out).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"status":"ANALYSIS_COMPLETED","candidate_count":report["candidate_count"],"valid_result_count":report["valid_result_count"],"input_error_count":report["input_error_count"],"mining_execution_enabled":False,"output":args.out},indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
