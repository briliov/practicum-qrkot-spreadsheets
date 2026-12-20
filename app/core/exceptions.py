"""Custom application exceptions."""


class ReportError(Exception):
    """Base exception for report generation and upload failures."""


class YandexDiskClientError(ReportError):
    """Raised when Yandex Disk API returns an error or invalid response."""


class ReportBuildError(ReportError):
    """Raised when Excel workbook generation fails."""
