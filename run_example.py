import os

from order_media import upload_order_media


def main() -> None:
    result = upload_order_media("order-1042", [b"x" * (5 * 1024 * 1024), b"back-image"],
                                bucket=os.environ.get("INFRAI_EXAMPLE_BUCKET", "shop-media"))
    print({"order_id": result.order_id, "status": result.status, "receipt": result.receipt})


if __name__ == "__main__":
    main()
