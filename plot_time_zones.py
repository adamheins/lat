import argparse

import cartopy.io.shapereader as shpreader
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np
from shapely.ops import linemerge, unary_union

from lat.cities import TORONTO, MONTREAL, NEW_YORK, IQALUIT, PANAMA_CITY

parser = argparse.ArgumentParser()
parser.add_argument("--show", action="store_true", help="Show the plot.")
args = parser.parse_args()

path = shpreader.natural_earth(resolution="10m", category="cultural", name="time_zones")
records = list(shpreader.Reader(path).records())

fig, ax = plt.subplots(figsize=(12, 6), subplot_kw={"projection": ccrs.Robinson()})
ax.set_global()

# Lighten the twilight colormap by blending it toward white, so the map beneath
# stays visible where the colormap is darkest (near UTC+0).
LIGHTEN = 0.5
colors = plt.get_cmap("twilight")(np.linspace(0, 1, 256))
colors[:, :3] = 1 - (1 - LIGHTEN) * (1 - colors[:, :3])
cmap = ListedColormap(colors)

# The 10m time zone data has far more detail than this map can show, which
# makes the SVG huge. Simplify the geometries after projecting them: simplifying
# in lat/lon first can make cartopy turn a zone near the date line inside out.
# The tolerance is in projected metres; 5 km is about 0.1 pt on this map.
SIMPLIFY_TOL = 5000
lonlat = ccrs.PlateCarree()

def project(geometry):
  return ax.projection.project_geometry(geometry, lonlat).simplify(SIMPLIFY_TOL)

# Fill each zone with an edge in its own color to hide seams between zones.
# snap=False stops Agg from snapping horizontal edges to whole pixels, which
# makes them render much heavier than the slanted ones.
for rec in records:
  offset = rec.attributes["zone"]  # numeric UTC offset, e.g. 8.0 or 5.5
  ax.add_geometries([project(rec.geometry)], ax.projection,
                    facecolor=cmap((offset + 12) / 26), edgecolor="face",
                    linewidth=0.3, snap=False)

# Draw the zone borders once, as a single merged geometry, so edges shared by
# neighbouring zones aren't drawn twice.
borders = linemerge(unary_union([rec.geometry.boundary for rec in records]))
ax.add_geometries([project(borders)], ax.projection, facecolor="none",
                  edgecolor="k", linewidth=0.2, snap=False)

ax.coastlines(linewidth=0.4)

# The equator and the prime meridian. Drawn as densely sampled lines in
# PlateCarree so they follow the projection exactly.
reference_line_style = dict(transform=ccrs.PlateCarree(), color="k",
                            linewidth=0.8, linestyle="--", zorder=4)
lons = np.linspace(-180, 180, 361)
ax.plot(lons, np.zeros_like(lons), **reference_line_style)
lats = np.linspace(-90, 90, 181)
ax.plot(np.zeros_like(lats), lats, **reference_line_style)

# Mark the cities, with each label offset (in points) from its marker. Toronto,
# Montreal and New York are close together, so their labels are spread out and
# joined to their markers by short leader lines.
label_offsets = [
  (TORONTO, (-60, 10)),
  (MONTREAL, (35, 18)),
  (NEW_YORK, (35, -12)),
  (IQALUIT, (25, 12)),
  (PANAMA_CITY, (-25, -30)),
]
for city, offset in label_offsets:
  x, y = ax.projection.transform_point(city.loc.longitude, city.loc.latitude,
                                       ccrs.PlateCarree())
  ax.plot(x, y, marker="o", markersize=4, color="k", zorder=5)
  ax.annotate(city.name, xy=(x, y), xytext=offset, textcoords="offset points",
              ha="left" if offset[0] > 0 else "right", va="center", fontsize=9,
              bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.8,
                        linewidth=0),
              arrowprops=dict(arrowstyle="-", color="k", linewidth=0.6,
                              shrinkA=0, shrinkB=2),
              zorder=5)

fig.savefig("plots/time_zones.svg", bbox_inches="tight")
if args.show:
  plt.show()
