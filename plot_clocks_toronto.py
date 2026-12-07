import argparse
from datetime import timedelta

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from lat import TimeType
from lat.cities import TORONTO
from lat.plotting import WORK_START, WORK_END, set_style, year_dates


EST = TimeType.STANDARD
EDT = TimeType.DAYLIGHT
DST = TimeType.DST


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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--show", action="store_true", help="Show the plot."
    )
    args = parser.parse_args()

    set_style()
    plot_clocks(TORONTO, year_dates())

    if args.show:
        plt.show()


main()
