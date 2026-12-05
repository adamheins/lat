from enum import Enum
from zoneinfo import ZoneInfo

from astral.sun import sunrise, sunset
from astral import LocationInfo
import numpy as np


def _hour_frac(dt):
    return dt.hour + dt.minute / 60


class TimeType(Enum):
    STANDARD = 0
    DAYLIGHT = 1
    DST = 2


class SunInfo:
    def __init__(self, date, sunrise, sunset, dst_offset):
        self.date = date
        self._sunrise = sunrise
        self._sunset = sunset
        self._dst_offset = dst_offset

    def _apply_timetype(self, times, timetype):
        if timetype == TimeType.DAYLIGHT:
            return times - self._dst_offset + 1
        elif timetype == TimeType.STANDARD:
            return times - self._dst_offset
        elif timetype == TimeType.DST:
            return times
        else:
            raise ValueError(f"Unexpected timetype: {timetype}")

    def sunrise(self, timetype):
        return self._apply_timetype(
            times=self._sunrise, timetype=timetype
        )

    def sunset(self, timetype):
        return self._apply_timetype(
            times=self._sunset, timetype=timetype
        )


class City:
    def __init__(self, name, region, timezone, latitude, longitude):
        self.name = name
        self.loc = LocationInfo(
            name=name,
            region=region,
            timezone=timezone,
            latitude=latitude,
            longitude=longitude,
        )
        self.tz = ZoneInfo(timezone)

    @property
    def far_north(self):
        return abs(self.loc.latitude) >= 60

    def _suninfo(self, date):
        # Use sunrise/sunset directly rather than sun(), which also computes
        # dawn/dusk and fails at high latitudes where twilight lasts all night.
        sr = sunrise(self.loc.observer, date=date, tzinfo=self.tz)
        ss = sunset(self.loc.observer, date=date, tzinfo=self.tz)
        dst_offset = sr.dst().seconds / 3600
        return _hour_frac(sr), _hour_frac(ss), dst_offset

    def suninfo(self, date):
        try:
            sunrises = []
            sunsets = []
            dst_offsets = []
            for d in date:
                sunrise, sunset, dst_offset = self._suninfo(date=d)
                sunrises.append(sunrise)
                sunsets.append(sunset)
                dst_offsets.append(dst_offset)

            sunrises = np.array(sunrises)
            sunsets = np.array(sunsets)
            dst_offsets = np.array(dst_offsets)
            return SunInfo(
                date=date,
                sunrise=sunrises,
                sunset=sunsets,
                dst_offset=dst_offsets,
            )
        except TypeError:
            sunrise, sunset, dst_offset = self._suninfo(date=date)
            return SunInfo(
                date=date,
                sunrise=sunrise,
                sunset=sunset,
                dst_offset=dst_offset,
            )
