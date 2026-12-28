#!/usr/bin/env python3
"""Read-only mining economics engine; never launches mining workers."""
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path
from quantum_optimizer import optimize_candidates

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

def _intelligence_assessment(record, baseline, index):
    """Conservative decision layer; advisory only and never starts mining."""
    base = {
        "candidate_index": index,
        "coin": baseline.get("coin", str(record.get("coin", "")).upper()),
        "baseline_status": baseline.get("status"),
        "confidence": "LOW_OPERATOR_SUPPLIED_INPUTS",
        "data_mode": "MANUAL_INPUTS_NO_LIVE_FEED",
        "autonomous_execution_enabled": False,
    }
    if baseline.get("status") != "POSITIVE_ESTIMATE":
        return {**base, "decision": "DO_NOT_MINE", "reason": "Baseline estimate is not positive."}

    stressed = dict(record)
    stressed["price_usd"] = float(record["price_usd"]) * 0.90
    stressed["network_hashrate_hs"] = float(record["network_hashrate_hs"]) * 1.10
    stressed["power_w"] = float(record["power_w"]) * 1.05
    stressed["electricity_usd_kwh"] = float(record["electricity_usd_kwh"]) * 1.10
    stressed["pool_fee_pct"] = min(float(record["pool_fee_pct"]) + 1.0, 99.99)
    stress_result = evaluate_candidate(stressed)

    gross = float(baseline["gross_usd_per_day"])
    net = float(baseline["estimated_net_usd_per_day"])
    energy = float(baseline["electricity_kwh_per_day"])
    margin_pct = (net / gross * 100.0) if gross > 0 else 0.0
    fee_adjusted_revenue = gross - float(baseline["pool_fee_usd_per_day"])
    break_even_electricity = (fee_adjusted_revenue / energy) if energy > 0 else None
    stress_net = float(stress_result.get("estimated_net_usd_per_day", 0.0))

    if stress_result.get("status") == "POSITIVE_ESTIMATE" and margin_pct >= 10.0:
        decision = "ELIGIBLE_FOR_HUMAN_REVIEW"
        reason = "Positive base estimate survives the conservative stress scenario; verify live inputs and hardware before any operation."
    else:
        decision = "WATCH_ONLY"
        reason = "The estimate is too fragile under conservative price, network, power, electricity and fee changes."

    return {
        **base,
        "decision": decision,
        "reason": reason,
        "estimated_net_usd_per_day": round(net, 8),
        "net_margin_pct": round(margin_pct, 4),
        "stress_net_usd_per_day": round(stress_net, 8),
        "stress_assumptions": {
            "coin_price_change_pct": -10.0,
            "network_hashrate_change_pct": 10.0,
            "power_change_pct": 5.0,
            "electricity_price_change_pct": 10.0,
            "pool_fee_increase_percentage_points": 1.0,
        },
        "break_even_electricity_usd_kwh": (
            round(break_even_electricity, 8) if break_even_electricity is not None else None
        ),
        "autonomous_execution_enabled": False,
    }


def rank_candidates(records):
    if not isinstance(records,list): raise InputError("input JSON must be an array")
    results=[]; errors=[]; intelligence=[]
    for i,record in enumerate(records):
        try:
            result=evaluate_candidate(record)
            results.append(result)
            intelligence.append(_intelligence_assessment(record,result,i))
        except InputError as exc:
            errors.append({"index":i,"error":str(exc)})
    ranked=sorted(results,key=lambda x:x.get("estimated_net_usd_per_day",float("-inf")),reverse=True)
    positives=[x for x in ranked if x.get("status")=="POSITIVE_ESTIMATE"]
    eligible=sum(1 for x in intelligence if x.get("decision")=="ELIGIBLE_FOR_HUMAN_REVIEW")
    watch=sum(1 for x in intelligence if x.get("decision")=="WATCH_ONLY")
    return {
        "product":"AEGIS CloudMine X",
        "mode":"READ_ONLY_MINING_INTELLIGENCE",
        "mining_execution_enabled":False,
        "autonomous_execution_enabled":False,
        "data_mode":"MANUAL_INPUTS_NO_LIVE_FEED",
        "confidence":"LOW_OPERATOR_SUPPLIED_INPUTS",
        "candidate_count":len(records),
        "valid_result_count":len(results),
        "input_error_count":len(errors),
        "ranked_candidates":ranked,
        "intelligence_assessments":intelligence,
        "decision_summary":{
            "eligible_for_human_review":eligible,
            "watch_only":watch,
            "do_not_mine":sum(1 for x in intelligence if x.get("decision")=="DO_NOT_MINE"),
        },
        "input_errors":errors,
        "best_positive_estimate":positives[0] if positives else None,
        "quantum_inspired_optimization":optimize_candidates(intelligence),
        "limitations":[
            "Advisory estimates only; not a mining result or guaranteed profit.",
            "All inputs are operator-supplied; no live network, price, pool or hardware telemetry is fetched.",
            "Stress testing is deterministic and cannot model all network, pool, tax, hardware or market risks.",
            "DOGE merged-mining rewards require pool-specific accounting and are not modeled separately.",
            "Free GitHub Actions and free Colab are not persistent mining infrastructure and must not be used to bypass acceptable-use limits.",
            "No hardware, pool, wallet, payout or cloud account is accessed.",
            "Human verification and owned or explicitly authorized compute are required before any real mining.",
        ],
    }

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
