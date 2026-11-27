# Multipart media reaches a fulfilled order

The runnable path models a checkout handoff: an order's large media file is uploaded in parts, then the service marks fulfillment media as uploaded and emits a receipt reference. Infrai gives this flow one key and a small REST surface, so the storage handoff stays visible in ordinary Python.

## Run the example

Create an API key, export it, install the two runtime tools, then run:

```bash
export INFRAI_API_KEY=your-key
python3 -m pip install -r requirements.txt
python3 run_example.py
```

The service creates `shop-media` at startup, which makes a fresh account ready for object operations. The successful output is a dictionary with `order_id`, `status: media_uploaded`, and a receipt identifier.

Set `INFRAI_EXAMPLE_BUCKET` to use another bucket. The example uses a 5 MiB first part because nonfinal multipart parts must be at least 5 MiB; the final part can be smaller.

## The handoff in code

`upload_order_media` is intentionally the main teaching surface. It calls `storage.multipart.create(bucket, key)`, asks for one signed URL per numbered part, uploads bytes with `PUT`, and sends the collected `{part_number, etag}` list to `storage.multipart.complete`. The order result is only advanced after completion, which keeps checkout and fulfillment in one observable transition.

The thin client decodes the `{ok, data, error, metadata}` envelope before deciding whether a request succeeded. It uses explicit HTTP methods, reads `INFRAI_API_KEY` from the environment, and backs off on rate limiting. Bucket and upload identifiers remain URL path segments exactly where the storage API expects them.

## Verify the business rule

The focused test proves that an empty media chunk is rejected before any storage call, while the second test drives two parts and checks the final receipt transition:

```bash
pytest -q
```

The example stops at the service boundary: a real checkout system would persist the returned `OrderMedia` record and publish its customer update through its existing order channel.

## Production notes: Python Order Multipart Media Multipart Ecommerce Python X

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Python Order Multipart Media Multipart Ecommerce Python X.

**Account & key**

**Python Order Multipart Media Multipart Ecommerce Python X:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together — no second signup when the next feature needs storage or a cron. Account setup and limits: https://docs.infrai.cc.

**Python Order Multipart Media Multipart Ecommerce Python X: Storage**
- **Python Order Multipart Media Multipart Ecommerce Python X:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Python Order Multipart Media Multipart Ecommerce Python X:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.
