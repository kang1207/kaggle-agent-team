"""Renew the Kaggle CLI's OAuth access token before it expires, and save it.

    python refresh_token.py [--min-left MINUTES]      # default: renew when under 60 minutes are left

Why: kagglesdk 0.1.37 renews a token only once it is 30 minutes PAST its expiry, so every command fails
for about 30 minutes each 12 hours. `kaggle auth print-access-token` creates a token but does not save it.

The token itself is never printed. Exit code 0: the saved token is good. 1: not logged in, or the renewal failed
(the saved credentials are then unchanged).
"""
import argparse
import sys
from datetime import datetime, timedelta, timezone

from kagglesdk.kaggle_client import KaggleClient
from kagglesdk.kaggle_creds import KaggleCredentials


def expiry(creds: KaggleCredentials) -> datetime:
    # kagglesdk has no public getter for this
    return creds._access_token_expiration or datetime.min.replace(tzinfo=timezone.utc)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-left", type=int, default=60, metavar="MINUTES")
    min_left = timedelta(minutes=ap.parse_args().min_left)
    with KaggleClient() as client:
        creds = KaggleCredentials.load(client=client)
        if creds is None:
            sys.exit("No OAuth login found. The user must run: kaggle auth login")
        if expiry(creds) - datetime.now(timezone.utc) > min_left:
            print(f"Still valid until {expiry(creds):%Y-%m-%d %H:%M} UTC, not renewed")
            return
        try:
            creds.refresh_access_token()  # also saves ~/.kaggle/credentials.json
        except Exception as e:
            sys.exit(f"Renewal failed ({type(e).__name__}); the saved credentials are unchanged")
        print(f"Renewed, valid until {expiry(creds):%Y-%m-%d %H:%M} UTC")


if __name__ == "__main__":
    main()
