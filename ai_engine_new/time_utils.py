from datetime import timezone, timedelta

import pandas as pd


UTC_PLUS_7 = timezone(timedelta(hours=7))


def format_datetime_utc_plus_7(value):
    if value is None or pd.isna(value):
        return "N/A"

    timestamp = pd.Timestamp(value)

    if timestamp.tzinfo is None:
        timestamp = timestamp.tz_localize("UTC")

    return timestamp.tz_convert(UTC_PLUS_7).strftime("%Y-%m-%d %H:%M:%S UTC+7")