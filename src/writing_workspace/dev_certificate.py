"""Provisions the self-signed TLS certificate uvicorn terminates HTTPS with.

Per ADR-0001 context: this is a self-hosted, single-user app on a home LAN,
so uvicorn terminates TLS directly with a self-signed certificate rather than
sitting behind a reverse proxy or a CA-issued certificate.
"""

import subprocess
from pathlib import Path

from writing_workspace.settings import settings

CERTS_DIR = settings.certs_dir
CERT_FILE = CERTS_DIR / "dev-cert.pem"
KEY_FILE = CERTS_DIR / "dev-key.pem"


def ensure_dev_certificate() -> tuple[Path, Path]:
    if CERT_FILE.exists() and KEY_FILE.exists():
        return CERT_FILE, KEY_FILE

    CERTS_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-sha256",
            "-days",
            "365",
            "-nodes",
            "-keyout",
            str(KEY_FILE),
            "-out",
            str(CERT_FILE),
            "-subj",
            "/CN=localhost",
        ],
        check=True,
    )
    return CERT_FILE, KEY_FILE
