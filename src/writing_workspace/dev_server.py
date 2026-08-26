"""Serves the app over HTTPS using a self-signed certificate."""

import uvicorn

from writing_workspace.dev_certificate import ensure_dev_certificate
from writing_workspace.settings import settings


def main() -> None:
    cert_file, key_file = ensure_dev_certificate()
    uvicorn.run(
        "writing_workspace.app:app",
        host=settings.host,
        port=settings.port,
        ssl_certfile=str(cert_file),
        ssl_keyfile=str(key_file),
    )


if __name__ == "__main__":
    main()
