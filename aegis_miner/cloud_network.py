"""Consent-gated accounting primitives for a future AEGIS worker network.

This module does not provision cloud VMs, execute remote code, or mine.
It validates opt-in node records and allocates only confirmed pool payouts
against pool-accepted share difficulty. No deposits or recruitment rewards.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from threading import RLock
from typing import Dict, Iterable


@dataclass(frozen=True)
class WorkerRegistration:
    worker_id: str
    owner_consent: bool
    provider_allows_mining: bool
    algorithm: str
    max_cpu_percent: int
    max_threads: int
    region: str = "unspecified"

    def validate(self) -> None:
        if not self.worker_id or len(self.worker_id) > 128:
            raise ValueError("worker_id must be 1..128 characters")
        if self.owner_consent is not True:
            raise ValueError("explicit owner consent is required")
        if self.provider_allows_mining is not True:
            raise ValueError("provider terms must explicitly allow mining")
        if self.algorithm != "rx/0":
            raise ValueError("only the configured rx/0 worker is currently supported")
        if isinstance(self.max_cpu_percent, bool) or not 1 <= self.max_cpu_percent <= 80:
            raise ValueError("max_cpu_percent must be between 1 and 80")
        if isinstance(self.max_threads, bool) or not 1 <= self.max_threads <= 256:
            raise ValueError("max_threads must be between 1 and 256")
        if not self.region or len(self.region) > 64:
            raise ValueError("region must be 1..64 characters")


@dataclass(frozen=True)
class AcceptedShare:
    share_id: str
    worker_id: str
    difficulty: Decimal
    pool_accepted: bool


@dataclass(frozen=True)
class PayoutAllocation:
    payout_id: str
    worker_id: str
    amount: Decimal


class CloudNetworkLedger:
    """In-memory reference ledger; production requires durable DB + signatures."""
    def __init__(self) -> None:
        self._workers: Dict[str, WorkerRegistration] = {}
        self._shares: Dict[str, AcceptedShare] = {}
        self._payout_ids: set[str] = set()
        self._settled_share_ids: set[str] = set()
        self._lock = RLock()

    def register(self, worker: WorkerRegistration) -> None:
        worker.validate()
        with self._lock:
            self._workers[worker.worker_id] = worker

    def record_share(self, share: AcceptedShare) -> None:
        if not share.share_id or not share.worker_id:
            raise ValueError("share_id and worker_id are required")
        try:
            difficulty = Decimal(str(share.difficulty))
        except (InvalidOperation, TypeError):
            raise ValueError("share difficulty must be a positive decimal")
        if not difficulty.is_finite() or difficulty <= 0:
            raise ValueError("share difficulty must be a positive finite decimal")
        if share.pool_accepted is not True:
            raise ValueError("only pool-accepted shares can enter payout accounting")
        with self._lock:
            if share.worker_id not in self._workers:
                raise ValueError("worker is not registered")
            if share.share_id in self._shares:
                raise ValueError("duplicate share_id")
            self._shares[share.share_id] = AcceptedShare(
                share.share_id, share.worker_id, difficulty, True
            )

    def allocate_confirmed_payout(
        self, payout_id: str, amount: Decimal | str | int
    ) -> list[PayoutAllocation]:
        """Allocate one externally confirmed pool payout by accepted difficulty.

        The caller must verify payout_id and amount against the pool's actual
        payout record before calling. This method cannot verify blockchain funds.
        """
        if not payout_id or payout_id in self._payout_ids:
            raise ValueError("payout_id is required and must be unique")
        try:
            total = Decimal(str(amount))
        except (InvalidOperation, TypeError):
            raise ValueError("payout amount must be a positive decimal")
        if not total.is_finite() or total <= 0:
            raise ValueError("payout amount must be positive and finite")
        with self._lock:
            weights: Dict[str, Decimal] = {}
            pending = [s for sid, s in self._shares.items() if sid not in self._settled_share_ids]
            for share in pending:
                weights[share.worker_id] = weights.get(share.worker_id, Decimal("0")) + share.difficulty
            denominator = sum(weights.values(), Decimal("0"))
            if denominator <= 0:
                raise ValueError("no pool-accepted work exists")
            self._payout_ids.add(payout_id)
            ordered = sorted(weights.items())
            allocations = []
            allocated = Decimal("0")
            quantum = Decimal("0.00000001")
            for index, (worker_id, weight) in enumerate(ordered):
                if index == len(ordered) - 1:
                    amount_for_worker = total - allocated
                else:
                    amount_for_worker = (total * weight / denominator).quantize(quantum)
                allocations.append(PayoutAllocation(payout_id, worker_id, amount_for_worker))
                allocated += amount_for_worker
            self._settled_share_ids.update(s.share_id for s in pending)
            return allocations

    @property
    def status(self) -> dict:
        with self._lock:
            accepted = len(self._shares)
            return {
                "registered_workers": len(self._workers),
                "pool_accepted_shares": accepted,
                "unsettled_accepted_shares": len(self._shares) - len(self._settled_share_ids),
                "unique_confirmed_payout_ids_accounted": len(self._payout_ids),
                "mining_active": False,
                "cloud_instances_provisioned": 0,
                "notice": "reference accounting only; no remote execution or payout transfer",
            }
