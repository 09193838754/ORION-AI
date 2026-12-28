"""Bounded task scheduler for AEGIS nonce-search workers.

This module schedules work; it does not create CPU capacity, launch remote
machines, connect to pools, submit shares, or manage wallets/payouts.
"""
from __future__ import annotations
from dataclasses import dataclass
from threading import Lock
from typing import Dict, Optional

@dataclass(frozen=True)
class NonceLease:
    lease_id: int
    worker_id: str
    start: int
    stop: int

class Virtual100CoreCoordinator:
    """A 100-slot control plane whose active workers are hardware-capped."""
    def __init__(self, nonce_start=0, nonce_stop=2**32, chunk_size=1_000_000,
                 virtual_slots=100, available_workers=1):
        if not (0 <= nonce_start < nonce_stop <= 2**32):
            raise ValueError("nonce range must be within [0, 2**32)")
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if not (1 <= virtual_slots <= 100):
            raise ValueError("virtual_slots must be between 1 and 100")
        if available_workers < 1:
            raise ValueError("available_workers must be positive")
        self.capacity = min(virtual_slots, available_workers)
        self.virtual_slots = virtual_slots
        self._next_nonce, self._nonce_stop = nonce_start, nonce_stop
        self._chunk_size = chunk_size
        self._next_lease_id = 1
        self._active: Dict[str, NonceLease] = {}
        self._retry = []
        self._completed = self._hashes_checked = 0
        self._found_nonce: Optional[int] = None
        self._lock = Lock()

    @property
    def status(self):
        with self._lock:
            return {"virtual_slots": self.virtual_slots,
                    "active_capacity": self.capacity,
                    "active_workers": len(self._active),
                    "completed_ranges": self._completed,
                    "hashes_checked": self._hashes_checked,
                    "next_nonce": self._next_nonce,
                    "nonce_stop": self._nonce_stop,
                    "found_nonce": self._found_nonce,
                    "exhausted": self._next_nonce >= self._nonce_stop
                                 and not self._retry and not self._active}

    def lease(self, worker_id):
        if not worker_id:
            raise ValueError("worker_id must be non-empty")
        with self._lock:
            if self._found_nonce is not None or worker_id in self._active:
                return None
            if len(self._active) >= self.capacity:
                return None
            if self._retry:
                start, stop = self._retry.pop(0)
            else:
                if self._next_nonce >= self._nonce_stop:
                    return None
                start = self._next_nonce
                stop = min(start + self._chunk_size, self._nonce_stop)
                self._next_nonce = stop
            lease = NonceLease(self._next_lease_id, worker_id, start, stop)
            self._next_lease_id += 1
            self._active[worker_id] = lease
            return lease

    def complete(self, worker_id, lease_id, hashes_checked, found_nonce=None):
        with self._lock:
            lease = self._active.get(worker_id)
            if lease is None or lease.lease_id != lease_id:
                raise ValueError("unknown or stale lease")
            if not (0 <= hashes_checked <= lease.stop - lease.start):
                raise ValueError("hashes_checked outside leased range")
            if found_nonce is not None and not (lease.start <= found_nonce < lease.stop):
                raise ValueError("found_nonce outside leased range")
            self._hashes_checked += hashes_checked
            self._completed += 1
            if found_nonce is not None and self._found_nonce is None:
                self._found_nonce = found_nonce
            del self._active[worker_id]

    def reclaim(self, worker_id, lease_id):
        """Requeue a lease only after the operator confirms worker shutdown."""
        with self._lock:
            lease = self._active.get(worker_id)
            if lease is None or lease.lease_id != lease_id:
                raise ValueError("unknown or stale lease")
            self._retry.insert(0, (lease.start, lease.stop))
            del self._active[worker_id]
