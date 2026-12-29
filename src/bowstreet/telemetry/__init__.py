"""Spans, and the content-addressed message store.

Two things are recorded, and they are not the same thing:

* **Traces** — what the agent says it did. Convenient, not evidence.
* **Audit** — what the supervisor observed and allowed. Authoritative.

Message content is stored once, addressed by hash; spans carry a reference to
a per-turn manifest. This keeps a 20-turn conversation linear instead of
quadratic without giving up exact reconstruction.
"""

from bowstreet.telemetry.audit import (
    AuditLog,
    CallRecord,
    JsonlAuditLog,
    MemoryAuditLog,
    ResultRecord,
)

__all__ = [
    "AuditLog",
    "CallRecord",
    "JsonlAuditLog",
    "MemoryAuditLog",
    "ResultRecord",
]
