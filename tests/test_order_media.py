import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
import order_media


def test_empty_media_is_rejected_before_storage_calls(monkeypatch):
    def unexpected(*args, **kwargs):
        raise AssertionError("storage should not be called")
    monkeypatch.setattr(order_media.storage.bucket, "create", unexpected)
    with pytest.raises(ValueError, match="non-empty"):
        order_media.upload_order_media("o-1", [b""])


def test_upload_transitions_order_and_submits_parts(monkeypatch):
    calls = []
    storage = order_media.storage
    monkeypatch.setattr(storage.bucket, "create", lambda name: calls.append(("bucket", name)) or {})
    monkeypatch.setattr(storage.multipart, "create", lambda b, k: calls.append(("create", b, k)) or {"upload_id": "u1"})
    monkeypatch.setattr(storage.multipart, "presign_part", lambda u, n: {"url": f"https://upload/{n}"})
    monkeypatch.setattr(storage.multipart, "complete", lambda u, p: calls.append(("complete", u, p)) or {})
    result = order_media.upload_order_media("o-2", [b"a", b"b"], put=lambda url, data: f"etag-{data.decode()}")
    assert result.status == "media_uploaded"
    assert calls[-1] == ("complete", "u1", [{"part_number": 1, "etag": "etag-a"}, {"part_number": 2, "etag": "etag-b"}])
