"""Load Google credentials from GOOGLE_PRIVATE_DIR and build API clients.

The token and client files stay in the private folder. They are never
copied into this project, never printed, and this module never opens a
browser: if the token cannot be used or refreshed, it raises an error.
"""

import os
from pathlib import Path

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Must match the scopes token.json was created with last week.
SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar",
]


def _private_dir() -> Path:
    value = os.environ.get("GOOGLE_PRIVATE_DIR")
    if not value:
        raise RuntimeError(
            "GOOGLE_PRIVATE_DIR is not set. Point it to the folder that "
            "holds token.json (for example C:\\my-private)."
        )
    path = Path(value)
    if not path.is_dir():
        raise RuntimeError("GOOGLE_PRIVATE_DIR does not point to a folder.")
    return path


def get_credentials() -> Credentials:
    """Return valid credentials, refreshing the token in place if needed."""
    token_path = _private_dir() / "token.json"
    if not token_path.is_file():
        raise RuntimeError("token.json was not found in GOOGLE_PRIVATE_DIR.")

    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if creds.valid:
        return creds

    if creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:
            raise RuntimeError(
                "The Google token could not be refreshed. Re-run last "
                "week's login script to create a new token.json. "
                "(This server never opens a browser.)"
            ) from None
        # Save the refreshed token back to the private folder only.
        token_path.write_text(creds.to_json(), encoding="utf-8")
        return creds

    raise RuntimeError(
        "token.json is not usable. Re-run last week's login script. "
        "(This server never opens a browser.)"
    )


def gmail_service():
    return build("gmail", "v1", credentials=get_credentials(),
                 cache_discovery=False)


def calendar_service():
    return build("calendar", "v3", credentials=get_credentials(),
                 cache_discovery=False)
