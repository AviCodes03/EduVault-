
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import create_client
from supabase.lib.client_options import SyncClientOptions

from app.database import SUPABASE_URL, SUPABASE_KEY


security = HTTPBearer()


def get_authenticated_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    access_token = credentials.credentials

    try:
        options = SyncClientOptions(
            headers={
                "Authorization": f"Bearer {access_token}"
            }
        )

        user_client = create_client(
            SUPABASE_URL,
            SUPABASE_KEY,
            options=options
        )

        response = user_client.auth.get_user(access_token)

        if not response.user:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

        return {
            "id": str(response.user.id),
            "client": user_client
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Authentication failed"
        )
