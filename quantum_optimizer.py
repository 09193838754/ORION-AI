"""Quantum-inspired QUBO selector for mining candidates.

This is classical simulated annealing over a binary quadratic objective.
It is NOT quantum hardware, machine learning, or a mining worker.
"""
from __future__ import annotations

import math
import random


def _energy(bits, scores, penalty):
    selected = sum(bits)
    reward = sum(bit * score for bit, score in zip(bits, scores))
    return -reward + penalty * (selected - 1) ** 2


def optimize_candidates(assessments, seed=17, sweeps=800):
    """Select one stress-tested candidate using a one-hot QUBO objective.

    Only ELIGIBLE_FOR_HUMAN_REVIEW candidates with positive stress net are
    eligible. Returns a recommendation; it never starts mining.
    """
    if not isinstance(assessments, list):
        raise ValueError("assessments must be a list")
    if not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    if not isinstance(sweeps, int) or sweeps < 1:
        raise ValueError("sweeps must be a positive integer")

    eligible = []
    for item in assessments:
        if not isinstance(item, dict):
            continue
        if item.get("decision") != "ELIGIBLE_FOR_HUMAN_REVIEW":
            continue
        try:
            stress_net = float(item["stress_net_usd_per_day"])
            candidate_index = int(item["candidate_index"])
        except (KeyError, TypeError, ValueError):
            continue
        if math.isfinite(stress_net) and stress_net > 0:
            eligible.append({
                "candidate_index": candidate_index,
                "coin": str(item.get("coin", "UNKNOWN")),
                "stress_net_usd_per_day": stress_net,
            })

    if not eligible:
        return {
            "optimizer": "CLASSICAL_SIMULATED_ANNEALING_QUBO",
            "quantum_hardware_used": False,
            "selected_candidate": None,
            "selected_candidate_index": None,
            "eligible_candidate_count": 0,
            "decision": "NO_SAFE_CANDIDATE",
            "mining_execution_enabled": False,
        }

    max_score = max(x["stress_net_usd_per_day"] for x in eligible)
    scores = [x["stress_net_usd_per_day"] / max_score for x in eligible]
    penalty = 2.0
    rng = random.Random(seed)
    bits = [0] * len(scores)
    best_bits = bits[:]
    best_energy = _energy(bits, scores, penalty)

    # Geometric cooling; each sweep attempts one flip per binary variable.
    total_steps = sweeps * len(scores)
    step = 0
    for _ in range(sweeps):
        for index in rng.sample(range(len(scores)), len(scores)):
            fraction = step / max(total_steps - 1, 1)
            temperature = 1.0 * (0.01 ** fraction)
            proposal = bits[:]
            proposal[index] = 1 - proposal[index]
            proposed_energy = _energy(proposal, scores, penalty)
            delta = proposed_energy - _energy(bits, scores, penalty)
            if delta <= 0 or rng.random() < math.exp(-delta / max(temperature, 1e-12)):
                bits = proposal
            current_energy = _energy(bits, scores, penalty)
            if current_energy < best_energy:
                best_energy = current_energy
                best_bits = bits[:]
            step += 1

    selected_positions = [i for i, bit in enumerate(best_bits) if bit]
    # Defensive one-hot fallback if annealing ended in an invalid state.
    if len(selected_positions) != 1:
        selected_positions = [max(range(len(scores)), key=lambda i: scores[i])]

    chosen = eligible[selected_positions[0]]
    return {
        "optimizer": "CLASSICAL_SIMULATED_ANNEALING_QUBO",
        "quantum_hardware_used": False,
        "selected_candidate": chosen,
        "selected_candidate_index": chosen["candidate_index"],
        "eligible_candidate_count": len(eligible),
        "qubo_energy": round(best_energy, 10),
        "decision": "RECOMMEND_HUMAN_REVIEW",
        "mining_execution_enabled": False,
        "note": "Quantum-inspired mathematical optimization on classical CPU; not quantum computing and not an autonomous miner.",
    }
