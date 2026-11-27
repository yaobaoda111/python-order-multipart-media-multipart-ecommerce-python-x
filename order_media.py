from dataclasses import dataclass
from hashlib import md5
from typing import Callable
from infrai_client import storage


@dataclass
class OrderMedia:
    order_id: str
    object_key: str
    status: str
    receipt: str


def upload_order_media(order_id: str, chunks: list[bytes], bucket: str = "shop-media", put: Callable = None) -> OrderMedia:
    if not chunks or any(len(chunk) == 0 for chunk in chunks):
        raise ValueError("media chunks must be non-empty")
    put = put or _put_part
    try:
        storage.bucket.create(bucket)
    except Exception:
        pass
    key = f"orders/{order_id}/media.bin"
    created = storage.multipart.create(bucket, key)
    upload_id = created["upload_id"]
    parts = []
    for number, chunk in enumerate(chunks, 1):
        signed = storage.multipart.presign_part(upload_id, number)
        etag = put(signed["url"], chunk)
        parts.append({"part_number": number, "etag": etag})
    storage.multipart.complete(upload_id, parts)
    return OrderMedia(order_id, key, "media_uploaded", f"receipt-{order_id}")


def _put_part(url: str, chunk: bytes) -> str:
    import requests
    response = requests.put(url, data=chunk, timeout=60)
    response.raise_for_status()
    return response.headers.get("ETag", md5(chunk).hexdigest())
