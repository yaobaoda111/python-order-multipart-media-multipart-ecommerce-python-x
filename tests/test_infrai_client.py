import infrai_client


def test_presign_part_includes_required_body_fields(monkeypatch):
    calls = []
    monkeypatch.setattr(infrai_client, "call", lambda *args: calls.append(args) or {"url": "signed"})
    assert infrai_client.storage.multipart.presign_part("upload-1", 2) == {"url": "signed"}
    assert calls == [("POST", "/v1/storage/multipart/presign_part/upload-1/2",
                      {"upload_id": "upload-1", "part_number": 2})]
