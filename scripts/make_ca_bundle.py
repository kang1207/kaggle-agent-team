"""Merge certifi's CA list with the certificates Windows trusts, for networks that intercept TLS.

    python make_ca_bundle.py [output.pem]      # default: ~/.kaggle/ca-bundle.pem

Then set REQUESTS_CA_BUNDLE to the printed path.
"""
import ssl
import sys
from pathlib import Path

import certifi

SERVER_AUTH = "1.3.6.1.5.5.7.3.1"


def main() -> None:
    if sys.platform != "win32":
        sys.exit("This script reads the Windows certificate store; it only runs on Windows.")
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / ".kaggle" / "ca-bundle.pem"
    ders = {
        der
        for store in ("ROOT", "CA")
        for der, encoding, trust in ssl.enum_certificates(store)
        if encoding == "x509_asn" and (trust is True or SERVER_AUTH in trust)
    }
    pems = [ssl.DER_cert_to_PEM_cert(der) for der in sorted(ders)]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(Path(certifi.where()).read_text(encoding="utf-8") + "\n" + "".join(pems), encoding="utf-8")
    ssl.create_default_context(cafile=str(out))  # fails here if the bundle is malformed
    print(f"{out}  (certifi + {len(pems)} Windows certificates)")


if __name__ == "__main__":
    main()
