"""Asynchronous Yandex Disk API client and FastAPI dependency."""

from collections.abc import AsyncGenerator
import logging
from types import TracebackType
from typing import Annotated, Self
from uuid import uuid4

from fastapi import Depends, HTTPException, status
import httpx

from app.core.config import settings
from app.core.exceptions import YandexDiskClientError

logger = logging.getLogger(__name__)

DEFAULT_REPORTS_FOLDER: str = 'QRKot Reports'
YANDEX_DISK_BASE_URL: str = 'https://cloud-api.yandex.net/v1/disk'
DEFAULT_REQUEST_TIMEOUT: float = 30.0


class BaseAsyncHTTPClient:
    """Base asynchronous HTTP client managing httpx.AsyncClient lifecycle."""

    def __init__(self, timeout: float = DEFAULT_REQUEST_TIMEOUT) -> None:
        """Initialize client with request timeout."""
        self._timeout: float = timeout
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> Self:
        """Open the asynchronous HTTP client session."""
        self._client = httpx.AsyncClient(timeout=self._timeout)
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Close the asynchronous HTTP client session."""
        if self._client is not None:
            try:
                await self._client.aclose()
            finally:
                self._client = None

    @property
    def client(self) -> httpx.AsyncClient:
        """Return active HTTP client or raise an error if uninitialized."""
        if self._client is None:
            raise RuntimeError(
                f'{self.__class__.__name__} must be used inside an async '
                'with block.',
            )
        return self._client


class YandexDiskClient(BaseAsyncHTTPClient):
    """Asynchronous client for interacting with Yandex Disk REST API."""

    def __init__(
        self,
        token: str,
        timeout: float = DEFAULT_REQUEST_TIMEOUT,
    ) -> None:
        """Initialize Yandex Disk client with OAuth token and timeout."""
        super().__init__(timeout=timeout)
        self.token: str = token
        self.base_url: str = YANDEX_DISK_BASE_URL
        self.headers: dict[str, str] = {'Authorization': f'OAuth {token}'}

    async def upload_report(
        self,
        title: str,
        content: bytes,
        folder: str = DEFAULT_REPORTS_FOLDER,
    ) -> str:
        """Create report file on Yandex Disk, upload content, and publish."""
        try:
            upload_url, file_path = await self.create_excel_file(title, folder)
            await self.upload_file(upload_url, content)
            return await self.publish_file(file_path)
        except httpx.HTTPStatusError as exc:
            logger.error(
                'Yandex Disk API returned HTTP status %s.',
                exc.response.status_code,
            )
            raise YandexDiskClientError(
                f'Yandex Disk API returned status {exc.response.status_code}.',
            ) from exc
        except httpx.RequestError as exc:
            logger.error(
                'Yandex Disk transport error: %s.',
                type(exc).__name__,
            )
            raise YandexDiskClientError(
                'Failed to communicate with Yandex Disk API.',
            ) from exc

    async def create_excel_file(
        self,
        title: str,
        folder: str = DEFAULT_REPORTS_FOLDER,
    ) -> tuple[str, str]:
        """Create folder if missing and fetch a pre-signed upload URL."""
        await self._create_folder(folder)

        safe_title = title.replace('/', '-')
        unique_suffix = uuid4().hex[:8]
        file_path = f'app:/{folder}/{safe_title}_{unique_suffix}.xlsx'
        response: httpx.Response = await self.client.get(
            f'{self.base_url}/resources/upload',
            headers=self.headers,
            params={'path': file_path, 'overwrite': 'false'},
        )
        response.raise_for_status()

        data: dict[str, object] = response.json()
        upload_url: object = data.get('href')

        if not isinstance(upload_url, str) or not upload_url:
            raise YandexDiskClientError(
                'Yandex Disk did not return an upload URL.',
            )

        return upload_url, file_path

    async def upload_file(self, upload_url: str, content: bytes) -> None:
        """Upload raw file bytes to the pre-signed Yandex Disk URL."""
        response: httpx.Response = await self.client.put(
            upload_url,
            headers={
                'Content-Type': (
                    'application/vnd.openxmlformats-officedocument.'
                    'spreadsheetml.sheet'
                ),
            },
            content=content,
        )
        response.raise_for_status()

    async def publish_file(self, file_path: str) -> str:
        """Publish a file on Yandex Disk and return its public URL."""
        params: dict[str, str] = {'path': file_path}

        publish_response: httpx.Response = await self.client.put(
            f'{self.base_url}/resources/publish',
            headers=self.headers,
            params=params,
        )
        publish_response.raise_for_status()

        meta_response: httpx.Response = await self.client.get(
            f'{self.base_url}/resources',
            headers=self.headers,
            params=params,
        )
        meta_response.raise_for_status()

        data: dict[str, object] = meta_response.json()
        public_url: object = data.get('public_url')

        if not isinstance(public_url, str) or not public_url:
            raise YandexDiskClientError(
                'Yandex Disk did not return a public URL.',
            )

        return public_url

    async def _create_folder(self, folder: str) -> None:
        """Create a folder on Yandex Disk if it does not already exist."""
        try:
            response: httpx.Response = await self.client.put(
                f'{self.base_url}/resources',
                headers=self.headers,
                params={'path': f'app:/{folder}'},
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code != status.HTTP_409_CONFLICT:
                raise


async def get_yandex_client() -> AsyncGenerator[YandexDiskClient]:
    """Provide an initialized YandexDiskClient dependency."""
    if not settings.yandex_disk_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                'Yandex Disk is not configured. Please add '
                'YANDEX_DISK_TOKEN to .env.'
            ),
        )

    async with YandexDiskClient(settings.yandex_disk_token) as client:
        yield client


YandexDiskClientDep = Annotated[YandexDiskClient, Depends(get_yandex_client)]
