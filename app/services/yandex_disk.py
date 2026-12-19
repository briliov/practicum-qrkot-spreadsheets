"""Service layer for generating Excel reports and uploading to Yandex Disk."""

import pandas as pd


def format_time_delta(delta) -> str:
    """Format timedelta into days and hours, or hours and minutes."""
    days, hours, minutes = pd.Timedelta(delta).components[:3]
    return f'{days} дн. {hours} ч.' if days else f'{hours} ч. {minutes} мин.'
