from __future__ import annotations

import base64
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from infrai_client import InfraiClient


@dataclass(frozen=True)
class TenantAccount:
    tenant_id: str
    account_id: str
    plan: str
    status: str
    admins: tuple[str, ...]


def snapshot_key(run_at: datetime) -> str:
    return f"snapshots/{run_at.astimezone(timezone.utc).strftime('%Y-%m-%dT%H-%M-%SZ')}.json"


def build_snapshot(accounts: list[TenantAccount]) -> bytes:
    active = [asdict(account) for account in accounts if account.status == "active"]
    document = {"created_at": datetime.now(timezone.utc).isoformat(), "accounts": active}
    return json.dumps(document, sort_keys=True, separators=(",", ":")).encode()


def nightly_snapshot(client: InfraiClient, bucket: str, accounts: list[TenantAccount], run_at: datetime) -> dict[str, Any]:
    created = client.create_bucket(bucket)
    bucket = created.get("name", bucket) if isinstance(created, dict) else bucket
    key = snapshot_key(run_at)
    try:
        payload = build_snapshot(accounts)
        encoded = base64.b64encode(payload).decode("ascii")
        client.put_object(bucket, key, encoded, idempotency_key=f"nightly-{run_at.date().isoformat()}")
        head = client.head_object(bucket, key)
        if not head.get("found", False):
            raise RuntimeError("snapshot was not confirmed")
        return {"bucket": bucket, "key": key, "bytes": len(payload), "active_accounts": sum(a.status == "active" for a in accounts)}
    except Exception:
        # Keep the identifiers captured above so a failed run cannot orphan its bucket.
        try:
            client.delete_object(bucket, key)
        finally:
            client.delete_bucket(bucket)
        raise
