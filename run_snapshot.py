from datetime import datetime, timezone

from infrai_client import InfraiClient
from snapshot_service import TenantAccount, nightly_snapshot


def main() -> None:
    accounts = [
        TenantAccount("acme", "acct-100", "growth", "active", ("owner@acme.test",)),
        TenantAccount("northstar", "acct-200", "trial", "suspended", ("admin@northstar.test",)),
    ]
    result = nightly_snapshot(InfraiClient(), "nightly-saas-snapshots", accounts, datetime.now(timezone.utc))
    print(f"stored {result['active_accounts']} active accounts at {result['bucket']}/{result['key']} ({result['bytes']} bytes)")


if __name__ == "__main__":
    main()
