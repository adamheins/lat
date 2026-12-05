import argparse
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from astral import LocationInfo
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from lat import TimeType
from lat.cities import TORONTO, MONTREAL, NEW_YORK, IQALUIT, PANAMA_CITY


YEAR = 2027

WORK_START = 9
WORK_END = 17

EST = TimeType.STANDARD
EDT = TimeType.DAYLIGHT
DST = TimeType.DST

plt.rcParams["axes.linewidth"] = 2
plt.rcParams["axes.titleweight"] = "bold"
plt.rcParams["legend.fontsize"] = 12


def hour_frac_to_str(f):
    h = int(f)
    m = round((f - h) * 60)
    return f"{h}h{m}m"


def plot_clocks(city, dates):
    start = dates[0]
    n_days = len(dates)
    suninfo = city.suninfo(dates)

    if city.far_north:
        yticks = [1, 5, 9, 13, 17, 21]
        ylim = [yticks[0] - 0.5, yticks[-1] + 2.5]
    else:
        yticks = [5, 9, 13, 17, 21]
        ylim = [yticks[0] - 1.5, yticks[-1] + 0.75]

    fig = plt.figure(figsize=(8, 8))
    plt.subplot(3, 1, 1)
    ax = plt.gca()
    plt.plot(
        suninfo.date, suninfo.sunset(DST), linewidth=2, label="Sunset"
    )
    plt.plot(
        suninfo.date, suninfo.sunrise(DST), linewidth=2, label="Sunrise"
    )
    plt.axhline(WORK_START, color="k")
    plt.axhline(WORK_END, color="k")
    plt.axhspan(WORK_START, WORK_END, color="k", alpha=0.1)
    plt.ylabel("Time of day")
    plt.title(f"Daylight Savings Time in {city.name}")
    plt.grid(axis="x")
    plt.xlim([start, start + timedelta(days=n_days - 1)])
    plt.yticks(yticks)
    plt.ylim(ylim)
    ax.yaxis.set_major_formatter(
        lambda h, _: f"{int(h):02d}:{int(round(h % 1 * 60)):02d}"
    )

    label_x = start + timedelta(days=15)
    label_y = 13
    label_bbox = dict(boxstyle="round", facecolor="white", alpha=0.8)
    ax.text(
        label_x,
        label_y,
        "Work day",
        fontsize=12,
        ha="left",
        va="center",
        bbox=label_bbox,
    )
    arrow_x = label_x + timedelta(days=20)
    ax.annotate(
        "",
        xy=(arrow_x, WORK_END - 0.25),
        xytext=(arrow_x, label_y + 1.5),
        arrowprops=dict(arrowstyle="->", color="black", lw=1.5),
    )
    ax.annotate(
        "",
        xy=(arrow_x, WORK_START + 0.25),
        xytext=(arrow_x, label_y - 1.5),
        arrowprops=dict(arrowstyle="->", color="black", lw=1.5),
    )

    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

    # EDT: this is what we have in the summer now (what people are doing
    # despite recommendations against it)
    plt.subplot(3, 1, 2)
    ax = plt.gca()
    plt.plot(dates, suninfo.sunset(EDT), linewidth=2)
    plt.plot(dates, suninfo.sunrise(EDT), linewidth=2)
    plt.axhline(WORK_START, color="k")
    plt.axhline(WORK_END, color="k")
    plt.axhspan(WORK_START, WORK_END, color="k", alpha=0.1)
    plt.ylabel("Time of day")
    plt.title("Permanent EDT")
    plt.grid(axis="x")
    # ax.tick_params(axis="x", labelbottom=False)
    plt.xlim([start, start + timedelta(days=364)])
    plt.yticks(yticks)
    plt.ylim(ylim)
    ax.yaxis.set_major_formatter(
        lambda h, _: f"{int(h):02d}:{int(round(h % 1 * 60)):02d}"
    )

    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

    # EST: what we have in winter now
    sunsets_est = suninfo.sunset(EST)
    sunrises_est = suninfo.sunrise(EST)
    plt.subplot(3, 1, 3)
    ax = plt.gca()
    plt.plot(dates, sunsets_est, linewidth=2)
    plt.plot(dates, sunrises_est, linewidth=2)
    plt.axhline(WORK_START, color="k")
    plt.axhline(WORK_END, color="k")
    plt.axhspan(WORK_START, WORK_END, color="k", alpha=0.1)
    plt.xlabel("Time of year")
    plt.ylabel("Time of day")
    plt.title("Permanent EST")
    plt.grid(axis="x")
    plt.xlim([start, start + timedelta(days=364)])
    plt.yticks(yticks)
    plt.ylim(ylim)
    ax.yaxis.set_major_formatter(
        lambda h, _: f"{int(h):02d}:{int(round(h % 1 * 60)):02d}"
    )

    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

    save_name = city.name.lower().replace(" ", "_")
    fig.legend(
        loc="outside lower center", ncols=2, bbox_to_anchor=(0.54, 0)
    )
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.12)
    fig.savefig(f"plots/clocks_{save_name}.svg")


def compute_leisure_time(suninfo, verbose=False):
    work_start = np.maximum(WORK_START, suninfo.sunrise(EST) + 1)
    work_end = np.minimum(WORK_END, suninfo.sunset(EST) - 1)
    work_day = work_end - work_start

    if verbose:
        n_days = len(suninfo.date)
        m = np.mean(work_day)
        days_affected = np.sum(work_day < 8)
        days_affected_percent = 100 * days_affected / n_days
        print(f"average daily working hours  = {hour_frac_to_str(m)}")
        print(f"average weekly working hours = {hour_frac_to_str(5*m)}")
        print(f"shortest work day hours      = {hour_frac_to_str(np.min(work_day))}")
        print(f"affects {days_affected}/{n_days} days ({days_affected_percent:.2f}%)")
    return work_start, work_end, work_day


def plot_leisure_time(cities, dates):
    start = dates[0]
    n_days = len(dates)
    n_cities = len(cities)

    fig = plt.figure(figsize=(8, 2 + 2.5 * n_cities))

    for i, city in enumerate(cities):
        suninfo = city.suninfo(dates)

        # ELT: Eastern Leisure Time
        print(city.name)
        work_start, work_end, work_day = compute_leisure_time(suninfo, verbose=True)
        if i < n_cities - 1:
            print()

        if city.far_north:
            yticks = [1, 5, 9, 13, 17, 21]
            ylim = [yticks[0] - 0.5, yticks[-1] + 2.5]
        else:
            yticks = [5, 9, 13, 17, 21]
            ylim = [yticks[0] - 1.5, yticks[-1] + 0.75]

        # leisure-adjusted time
        plt.subplot(n_cities, 1, i + 1)
        ax = plt.gca()
        plt.plot(
            dates, suninfo.sunrise(EST), linewidth=2, label="Sunset" if i == 0 else None
        )
        plt.plot(
            dates, suninfo.sunset(EST), linewidth=2, label="Sunrise" if i == 0 else None
        )
        plt.plot(dates, work_start, color="k")
        plt.plot(dates, work_end, color="k")
        plt.fill_between(
            dates, work_start, work_end, color="k", alpha=0.1
        )
        if i == n_cities - 1:
            plt.xlabel("Time of year")
        plt.ylabel("Time of day")
        ew = "E" if city.loc.longitude >= 0 else "W"
        ns = "N" if city.loc.latitude >= 0 else "S"
        latlong = f"({abs(city.loc.latitude):.1f}°{ns}, {abs(city.loc.longitude):.1f}°{ew})"
        if i == 0:
            plt.title(f"Eastern Leisure Time in {city.name} {latlong}")
        else:
            plt.title(f"{city.name} {latlong}")
        plt.grid(axis="x")
        plt.xlim([start, start + timedelta(days=364)])
        plt.yticks(yticks)
        plt.ylim(ylim)

        ax.yaxis.set_major_formatter(
            lambda h, _: f"{int(h):02d}:{int(round(h % 1 * 60)):02d}"
        )
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

        # only label the first plot
        if i == 0:
            if city.far_north:
                label_x = start + timedelta(days=75)
            else:
                label_x = start + timedelta(days=15)
            label_y = 13
            label_bbox = dict(
                boxstyle="round", facecolor="white", alpha=0.8
            )

            ax.text(
                label_x,
                label_y,
                "Modified work day",
                fontsize=12,
                ha="left",
                va="center",
                bbox=label_bbox,
            )

            arrow_x = label_x + timedelta(days=30)
            suninfo = city.suninfo(date=arrow_x)
            work_start = np.maximum(
                WORK_START, suninfo.sunrise(EST) + 1
            )
            work_end = np.minimum(WORK_END, suninfo.sunset(EST) - 1)

            ax.annotate(
                "",
                xy=(arrow_x, work_end - 0.25),
                xytext=(
                    arrow_x,
                    label_y + (1.5 if city.far_north else 1.25),
                ),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.5),
            )
            ax.annotate(
                "",
                xy=(arrow_x, work_start + 0.25),
                xytext=(
                    arrow_x,
                    label_y - (1.5 if city.far_north else 1.25),
                ),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.5),
            )

    fig.legend(
        loc="outside lower center", ncols=2, bbox_to_anchor=(0.54, 0)
    )
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.07)
    fig.savefig(f"plots/elt.svg")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--show", action="store_true", help="Show the plots."
    )
    args = parser.parse_args()

    start = date(YEAR, 1, 1)
    n_days = (date(YEAR + 1, 1, 1) - start).days  # handle leap years
    dates = [start + timedelta(days=i) for i in range(n_days)]

    plot_clocks(TORONTO, dates)
    plot_leisure_time([TORONTO, MONTREAL, NEW_YORK, IQALUIT, PANAMA_CITY], dates)

    # suninfo = PANAMA_CITY.suninfo(dates)
    # print(f"\n{PANAMA_CITY.name}")
    # compute_leisure_time(suninfo, verbose=True)

    if args.show:
        plt.show()


main()
