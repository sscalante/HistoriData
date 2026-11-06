from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, jwk, JWTError
import httpx

from app.config import SUPABASE_URL, SUPABASE_ANON_KEY, JWT_SECRET, JWT_ALGORITHM

security = HTTPBearer(auto_error=False)

# Cache for JWKS
_jwks_cache = None


async def get_jwks() -> dict:
    """Fetch JWKS from Supabase."""
    global _jwks_cache
    if _jwks_cache is None:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{SUPABASE_URL}/auth/v1/.well-known/jwks.json")
            response.raise_for_status()
            _jwks_cache = response.json()
    return _jwks_cache


async def verify_supabase_jwt(token: str) -> dict:
    """Verify Supabase JWT using JWKS (RS256) with HS256 fallback."""
    try:
        header = jwt.get_unverified_header(token)
        kid = header.get("kid")

        # Try RS256 with JWKS first
        try:
            jwks = await get_jwks()
            signing_key = None
            for key in jwks.get("keys", []):
                if key.get("kid") == kid:
                    signing_key = jwk.construct(key)
                    break

            if signing_key:
                payload = jwt.decode(
                    token,
                    key=signing_key.to_pem(),
                    algorithms=["RS256"],
                    options={"verify_aud": False}
                )
                return payload
        except JWTError:
            pass

        # Fallback to HS256 with secret (dev/local tokens)
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=["HS256"],
            options={"verify_aud": False}
        )
        return payload
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user_id(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> str:
    """Extract user_id from Supabase JWT."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = await verify_supabase_jwt(credentials.credentials)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing user_id",
        )
    return user_id


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> dict:
    """Get full user payload from Supabase JWT."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = await verify_supabase_jwt(credentials.credentials)
    return payload


# Optional: for endpoints that work with or without auth
async def get_optional_user_id(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[str]:
    """Get user_id if token is valid, otherwise None."""
    if not credentials:
        return None
    try:
        payload = await verify_supabase_jwt(credentials.credentials)
        return payload.get("sub")
    except HTTPException:
        return None