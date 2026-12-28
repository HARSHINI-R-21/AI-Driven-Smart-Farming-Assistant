
import os
from pathlib import Path
from threading import Lock

import firebase_admin
from firebase_admin import auth, credentials
from dotenv import load_dotenv

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


load_dotenv()

security = HTTPBearer(auto_error=False)

EXPECTED_PROJECT_ID = "smart-farming-assistant-60219"
_firebase_init_lock = Lock()


def initialize_firebase():
    """Initialize the default Firebase app safely across concurrent requests."""

    with _firebase_init_lock:
        try:
            firebase_admin.get_app()
            return
        except ValueError:
            pass

        credential_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_PATH")

        if not credential_path:
            raise RuntimeError(
                "Firebase service account path is not configured."
            )

        path = Path(credential_path)

        if not path.is_file():
            raise RuntimeError(
                "Firebase service account file was not found."
            )

        credential = credentials.Certificate(str(path))

        if credential.project_id != EXPECTED_PROJECT_ID:
            raise RuntimeError(
                "Firebase project ID does not match the expected project."
            )

        firebase_admin.initialize_app(credential)
def verify_firebase_token(
    credentials_data: HTTPAuthorizationCredentials = Depends(security)
):
    """Verify the Firebase ID token sent by the frontend."""

    if credentials_data is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required. Please log in.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        initialize_firebase()

        decoded_token = auth.verify_id_token(
            credentials_data.credentials
        )

        return decoded_token

    except HTTPException:
        raise

    except Exception as error:
        print(
            f"Firebase token verification failed: "
            f"{type(error).__name__}: {error}",
            flush=True,
        )
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def verify_admin(
    current_user: dict = Depends(verify_firebase_token)
):
    """Allow access only to Firebase users with the admin custom claim."""

    if current_user.get("admin") is not True:
        raise HTTPException(
            status_code=403,
            detail="Administrator access required.",
        )

    return current_user
