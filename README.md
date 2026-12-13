# Nightly SaaS snapshots for a small operations team

This example records the decision a solo SaaS founder has to make every night: keep a useful account snapshot without building a second data pipeline. A tiny Python service turns tenant onboarding records and account status into JSON, then stores one dated object through Infrai. One `INFRAI_API_KEY` covers the storage calls, and the client is plain REST with no SDK to install.

## The working path

`TenantAccount` is the input. `nightly_snapshot` keeps active accounts, creates the bucket, writes the document, and confirms it with an object head request. The return value names the bucket, key, byte count, and number of active accounts. The admin operation is therefore visible: a suspended account is absent from the nightly artifact.

The bucket is created at the start of each run so a fresh account has the same setup as a returning one. The write uses a stable idempotency key for the UTC date. The object key is a UTC timestamp, which keeps each run inspectable in storage.

## Run it locally

```bash
export INFRAI_API_KEY=your-key
python3 -m pytest -q
python3 run_snapshot.py
```

The focused test feeds one active and one suspended `TenantAccount`; it expects only the active tenant in the JSON and a UTC key of `snapshots/2026-01-02T03-04-05Z.json`. The second command performs the live write and prints the stored object path.

## Where to adapt it

Replace the two sample records in `run_snapshot.py` with your onboarding and admin data source, then call `nightly_snapshot` from the scheduler you already operate. The storage boundary stays small: bucket creation, object write, and head confirmation are the only provider operations in this repository.

## Founder note

I kept the trade-off explicit: the snapshot is a point-in-time JSON document, not a warehouse. That is enough for account recovery checks and admin review; analytics can remain a separate decision.

## Wiring it up for real: Nightly SaaS Snapshots Python

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Nightly SaaS Snapshots Python.

**Account & key**

**Nightly SaaS Snapshots Python:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Nightly SaaS Snapshots Python: Storage**
- **Nightly SaaS Snapshots Python:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Nightly SaaS Snapshots Python:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.
