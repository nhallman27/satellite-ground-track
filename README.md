# Satellite Ground Track Visualizer

A Python tool that fetches live TLE (Two-Line Element) satellite data from Celestrak and plots real-time ground tracks on an interactive world map.

## Features

- **Mode A — Manual Input:** Enter any NORAD catalog number to fetch and plot up to 8 satellites simultaneously on a single map
- **Mode B — Map Click:** Click any point on a world map to automatically find and plot the 8 nearest satellites to that location in real time
- Each satellite is plotted in a distinct color with a star marker showing its current position
- Ground tracks represent one full orbit (90 minutes) calculated at 60-second intervals
- Output is saved automatically as a PNG file after every run

## How It Works

1. TLE data is fetched live from [Celestrak](https://celestrak.org) using their public API
2. The `sgp4` library propagates each satellite's orbit using its TLE parameters
3. Positions are calculated at 60-second intervals and converted from space coordinates (x, y, z) to latitude and longitude
4. Tracks are plotted on a world map using `cartopy` and `matplotlib`
5. In Mode B, the Haversine formula calculates ground distance between the clicked point and every tracked satellite to find the nearest 8

## Technologies Used

- `sgp4` — Satellite orbit propagation from TLE data
- `cartopy` — World map rendering and geographic projections
- `matplotlib` — Plotting and interactive map clicks
- `numpy` — Coordinate math and array handling
- `requests` — Live data fetching from Celestrak API

## Installation

This project requires Miniconda or Anaconda to install Cartopy on Windows.

```bash
conda install -c conda-forge cartopy
pip install sgp4 requests numpy matplotlib
```

## Usage

```bash
python ground_track.py
```

You will be prompted to choose a mode:

- **A** — Enter NORAD catalog numbers manually. Find IDs at [Celestrak](https://celestrak.org) or [N2YO](https://www.n2yo.com)
- **B** — A blank world map opens. Click any location to find and plot the 8 nearest satellites

## Example NORAD IDs

| NORAD | Satellite |
|-------|-----------|
| 25544 | ISS (International Space Station) |
| 20580 | Hubble Space Telescope |
| 43013 | NOAA-20 |
| 27424 | Aqua |
| 39084 | Suomi NPP |

## Notes

- Celestrak updates their satellite data every 2 hours. If the main list is cached, the script automatically falls back to multiple group lists
- Ground tracks do not loop back to their start point — this is physically accurate, as Earth rotates beneath the satellite during each orbit, shifting the track westward
- Satellites in similar orbits (e.g. ISS cluster) may have overlapping ground tracks on the map