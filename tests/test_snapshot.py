from datetime import datetime, timezone

from snapshot_service import TenantAccount, build_snapshot, snapshot_key


def test_snapshot_keeps_active_accounts_and_uses_utc_key() -> None:
    accounts = [
        TenantAccount("acme", "a1", "growth", "active", ("owner@acme.test",)),
        TenantAccount("old", "a2", "free", "suspended", ("admin@old.test",)),
    ]
    document = build_snapshot(accounts).decode()
    assert '"tenant_id":"acme"' in document
    assert '"tenant_id":"old"' not in document
    assert snapshot_key(datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)) == "snapshots/2026-01-02T03-04-05Z.json"
