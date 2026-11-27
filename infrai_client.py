import os
import time
from typing import Any
import requests

BASE_URL = "https://api.infrai.cc"


class InfraiError(RuntimeError):
    def __init__(self, error: Any, status: int):
        super().__init__(str(error))
        self.error = error
        self.status = status


def call(method: str, path: str, payload: dict | None = None) -> dict:
    key = os.environ["INFRAI_API_KEY"]
    for attempt in range(4):
        response = requests.request(method, BASE_URL + path, json=payload,
                                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, timeout=30)
        envelope = response.json()
        if envelope.get("ok"):
            return envelope.get("data", {})
        if response.status_code == 429 and attempt < 3:
            delay = float(response.headers.get("Retry-After", 2 ** attempt))
            time.sleep(delay)
            continue
        raise InfraiError(envelope.get("error", {}), response.status_code)
    raise InfraiError({"message": "retry limit"}, 429)


class Bucket:
    def create(self, name: str) -> dict:
        return call("POST", "/v1/storage/bucket/create", {"name": name})

class Multipart:
    def create(self, bucket: str, key: str) -> dict:
        return call("POST", f"/v1/storage/multipart/create/{bucket}", {"key": key})

    def presign_part(self, upload_id: str, part_number: int) -> dict:
        return call("POST", f"/v1/storage/multipart/presign_part/{upload_id}/{part_number}",
                    {"upload_id": upload_id, "part_number": part_number})

    def complete(self, upload_id: str, parts: list[dict]) -> dict:
        return call("POST", f"/v1/storage/multipart/complete/{upload_id}", {"parts": parts})


# The public call shape is `infrai.storage.multipart.create`; the local object
# is named `storage` so the example's capability mapping stays explicit.
storage = type("Storage", (), {"bucket": Bucket(), "multipart": Multipart()})()
