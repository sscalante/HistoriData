"""Supabase Storage service for file uploads."""

import os
import httpx
from typing import Optional, BinaryIO
from datetime import datetime, timedelta

from app.config import (
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY,
    STORAGE_BUCKET_FUENTES,
)


class SupabaseStorage:
    """Wrapper for Supabase Storage operations."""
    
    def __init__(self):
        self.base_url = f"{SUPABASE_URL}/storage/v1"
        self.headers = {
            "Authorization": f"Bearer {SUPABASE_SERVICE_ROLE_KEY}",
            "apikey": SUPABASE_SERVICE_ROLE_KEY,
        }
    
    async def upload_file(
        self,
        bucket: str,
        path: str,
        file_content: bytes,
        content_type: str = "application/octet-stream",
        upsert: bool = False
    ) -> dict:
        """Upload a file to Supabase Storage."""
        async with httpx.AsyncClient() as client:
            url = f"{self.base_url}/object/{bucket}/{path}"
            params = {"upsert": str(upsert).lower()}
            headers = {**self.headers, "Content-Type": content_type}
            
            response = await client.post(
                url,
                params=params,
                headers=headers,
                content=file_content
            )
            response.raise_for_status()
            return response.json()
    
    async def download_file(self, bucket: str, path: str) -> bytes:
        """Download a file from Supabase Storage."""
        async with httpx.AsyncClient() as client:
            url = f"{self.base_url}/object/{bucket}/{path}"
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            return response.content
    
    async def delete_file(self, bucket: str, path: str) -> bool:
        """Delete a file from Supabase Storage."""
        async with httpx.AsyncClient() as client:
            url = f"{self.base_url}/object/{bucket}/{path}"
            response = await client.delete(url, headers=self.headers)
            return response.status_code == 200
    
    async def create_signed_url(
        self,
        bucket: str,
        path: str,
        expires_in: int = 3600  # 1 hour default
    ) -> str:
        """Create a signed URL for temporary access."""
        async with httpx.AsyncClient() as client:
            url = f"{self.base_url}/object/sign/{bucket}/{path}"
            params = {"expires_in": expires_in}
            response = await client.post(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            # Supabase returns signedURL, we need to prepend the base URL
            signed_path = data.get("signedURL")
            if signed_path:
                return f"{SUPABASE_URL}/storage/v1{signed_path}"
            raise ValueError("Failed to create signed URL")
    
    async def list_files(self, bucket: str, folder: str = "") -> list:
        """List files in a bucket/folder."""
        async with httpx.AsyncClient() as client:
            url = f"{self.base_url}/object/list/{bucket}"
            params = {"prefix": folder} if folder else {}
            response = await client.post(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()


# Singleton instance
storage = SupabaseStorage()


# Helper functions for fuentes_primarias
async def upload_fuente_adjunto(
    user_id: str,
    fuente_id: int,
    file_content: bytes,
    filename: str,
    content_type: str
) -> dict:
    """Upload an adjunto for a fuente primaria."""
    # Path: user_id/fuente_id/timestamp_filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = filename.replace(" ", "_")
    path = f"{user_id}/{fuente_id}/{timestamp}_{safe_filename}"
    
    result = await storage.upload_file(
        bucket=STORAGE_BUCKET_FUENTES,
        path=path,
        file_content=file_content,
        content_type=content_type
    )
    
    return {
        "path": path,
        "full_path": result.get("Key", path),
        "bucket": STORAGE_BUCKET_FUENTES,
    }


async def create_fuente_adjunto_signed_url(
    bucket: str,
    path: str,
    expires_in: int = 3600
) -> str:
    """Create a signed URL for a fuente adjunto."""
    return await storage.create_signed_url(bucket, path, expires_in)


async def delete_fuente_adjunto(bucket: str, path: str) -> bool:
    """Delete a fuente adjunto."""
    return await storage.delete_file(bucket, path)