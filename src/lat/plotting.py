"""Settings shared by the plotting scripts."""

from datetime import date, timedelta

import matplotlib.pyplot as plt


YEAR = 2027

WORK_START = 9
WORK_END = 17


def year_dates(year=YEAR):
    """Every date in the year (handles leap years)."""
    start = date(year, 1, 1)
    n_days = (date(year + 1, 1, 1) - start).days
    return [start + timedelta(days=i) for i in range(n_days)]


def set_style():
    plt.rcParams["axes.linewidth"] = 2
    plt.rcParams["axes.titleweight"] = "bold"
    plt.rcParams["legend.fontsize"] = 12
