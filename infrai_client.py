"""Small typed REST client for the storage calls used by the snapshot service."""

from __future__ import annotations

import os
import time
from typing import Any

import requests


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, api_key: str | None = None, session: requests.Session | None = None):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = "https://api.infrai.cc"
        self.session = session or requests.Session()

    def _call(self, method: str, path: str, body: dict[str, Any] | None = None) -> Any:
        for attempt in range(4):
            response = self.session.request(
                method=method,
                url=self.base_url + path,
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json=body,
                timeout=30,
            )
            envelope = response.json()
            if not envelope.get("ok"):
                if response.status_code == 429 and attempt < 3:
                    delay = int(response.headers.get("Retry-After", 2**attempt))
                    time.sleep(delay)
                    continue
                error = envelope.get("error", {})
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, response.status_code)
            return envelope.get("data")
        raise InfraiError("RATE_LIMITED", {}, 429)

    def create_bucket(self, name: str) -> Any:
        return self._call("POST", "/v1/storage/bucket/create", {"name": name})

    def put_object(self, bucket: str, key: str, data_base64: str, idempotency_key: str) -> Any:
        return self._call(
            "PUT",
            f"/v1/storage/object/put/{bucket}/{key}",
            {"data_base64": data_base64, "idempotency_key": idempotency_key},
        )

    def head_object(self, bucket: str, key: str) -> Any:
        return self._call("GET", f"/v1/storage/object/head/{bucket}/{key}")

    def list_objects(self, bucket: str) -> Any:
        return self._call("GET", f"/v1/storage/object/list/{bucket}")

    def delete_object(self, bucket: str, key: str) -> Any:
        return self._call("DELETE", f"/v1/storage/object/delete/{bucket}/{key}")

    def delete_bucket(self, bucket: str) -> Any:
        return self._call("DELETE", f"/v1/storage/bucket/delete/{bucket}")
