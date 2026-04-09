"""MinIO client wrapper."""

import io
import logging
from datetime import timedelta

from minio import Minio

from app.core.config import settings
from app.core.exceptions import StorageError

logger = logging.getLogger(__name__)


class MinioClient:
    def __init__(self) -> None:
        self.endpoint = settings.MINIO_ENDPOINT
        self.bucket = settings.MINIO_BUCKET_NAME
        
        # Don't fail immediately on init if minio isn't up, lazy connect
        self._client: Minio | None = None
        
    @property
    def client(self) -> Minio:
        if self._client is None:
            self._client = Minio(
                self.endpoint,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=settings.MINIO_SECURE,
            )
        return self._client
        
    def _ensure_bucket(self) -> None:
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
        except Exception as e:
            logger.error("MinIO bucket creation failed: %s", str(e))
            raise StorageError(f"Failed to access/create bucket {self.bucket}")
            
    def upload_file(self, file_bytes: bytes, object_name: str, content_type: str) -> str:
        self._ensure_bucket()
        try:
            length = len(file_bytes)
            data_stream = io.BytesIO(file_bytes)
            self.client.put_object(
                bucket_name=self.bucket,
                object_name=object_name,
                data=data_stream,
                length=length,
                content_type=content_type,
            )
            return object_name
        except Exception as e:
            logger.error("MinIO upload failed: %s", str(e))
            raise StorageError("Failed to upload file")

    def get_presigned_url(self, object_name: str, expiry_seconds: int = 900) -> str:
        try:
            return self.client.get_presigned_url(
                "GET", 
                self.bucket, 
                object_name, 
                expires=timedelta(seconds=expiry_seconds)
            )
        except Exception as e:
            logger.error("Generate presigned URL failed: %s", str(e))
            raise StorageError("Failed to get file URL")
            
    def delete_file(self, object_name: str) -> None:
        try:
            self.client.remove_object(self.bucket, object_name)
        except Exception as e:
            logger.error("Delete file failed: %s", str(e))
            
    def health_check(self) -> bool:
        try:
            # Just listing buckets confirms auth/connectivity
            self.client.list_buckets()
            return True
        except Exception as e:
            logger.warning("MinIO health check failed: %s", str(e))
            return False

minio_client = MinioClient()
