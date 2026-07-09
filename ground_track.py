import requests
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from sgp4.api import Satrec, jday
from datetime import datetime, timezone, timedelta
import math

# config
colors = ["red", "orange", "yellow", "lime", "blue", "purple", "magenta", "white"]
celestrak_all_url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=TLE"

# functions
def fetch_tle(norad_id):
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad_id}&FORMAT=TLE"
    try:
        response = requests.get(url, timeout=20)
    except requests.exceptions.ConnectTimeout:
        print("  Could not reach Celestrak — server may be temporarily down. Try again in a few minutes.")
        return None, None, None
    lines = response.text.strip().splitlines()
    if len(lines) < 3:
        return None, None, None
    return lines[0].strip(), lines[1].strip(), lines[2].strip()

def calculate_track(line1, line2):
    satellite = Satrec.twoline2rv(line1, line2)
    start_time = datetime.now(timezone.utc)
    times = [start_time + timedelta(seconds = 60 * i) for i in range(90)]
    lats, longs = [], []
    for t in times:
        jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second)
        error, position, velocity = satellite.sgp4(jd, fr)
        if error == 0:
            x, y, z = position
            long = np.degrees(np.arctan2(y, x))
            lat = np.degrees(np.arctan2(z, np.sqrt(x**2 + y**2)))
            lats.append(lat)
            longs.append(long)
    return lats, longs

def get_current_position(line1, line2):
    satellite = Satrec.twoline2rv(line1, line2)
    t = datetime.now(timezone.utc)
    jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second)
    error, position, velocity = satellite.sgp4(jd, fr)
    if error == 0:
        x, y, z = position
        lon = np.degrees(np.arctan2(y, x))
        lat = np.degrees(np.arctan2(z, np.sqrt(x**2 + y**2)))
        return lat, lon
    return None, None

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

def draw_base_map(ax):
    ax.add_feature(cfeature.LAND, color = "lightgray")
    ax.add_feature(cfeature.OCEAN, color = "lightblue")
    ax.add_feature(cfeature.COASTLINE, linewidth = 0.5)
    ax.add_feature(cfeature.BORDERS, linewidth = 0.3)
    ax.gridlines(draw_labels = True, linewidth = 0.3, color = "gray", linestyle = "--")
    ax.set_global()

def plot_ground_tracks(satellites):
    fig = plt.figure(figsize = (16, 8))
    ax = fig.add_subplot(1, 1, 1, projection = ccrs.PlateCarree())
    draw_base_map(ax)

    for i, sat in enumerate(satellites):
        color = colors[i % len(colors)]
        ax.plot(sat["longs"], sat["lats"], color = color, linewidth = 1.5, transform = ccrs.Geodetic(), label = sat["name"])
        ax.plot(sat["longs"][0], sat["lats"][0], marker = "*", color = color, markersize = 12, transform = ccrs.Geodetic())

    ax.set_title(f"Satellite Ground Tracks — {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", fontsize = 14)
    plt.legend(loc = "lower left", facecolor = "black", labelcolor = "white", fontsize = 8)
    plt.tight_layout()
    plt.savefig("ground_track.png", dpi = 150)
    print("Plot saved as ground_track.png")
    plt.show()

# manual norad input (mode A)
def mode_manual():
    num_satellites = int(input("How many satellites do you want to plot? (1-8): "))
    num_satellites = max(1, min(8, num_satellites))
    satellites = []
    for i in range(num_satellites):
        norad_id = input(f"Enter NORAD catalog number for satellite {i + 1}: ").strip()
        print(f"  Fetching TLE data for NORAD {norad_id}...")
        name, line1, line2 = fetch_tle(norad_id)
        if name is None:
            print(f"  Could not find satellite with NORAD ID {norad_id}, skipping.")
            continue
        print(f"  Found: {name}")
        lats, longs = calculate_track(line1, line2)
        satellites.append({"name": name, "lats": lats, "longs": longs})
    return satellites

# interactive map click (mode B)
def mode_click():
    print("Fetching full active satellite list from Celestrak...")
    print("This may take 15-20 seconds...")
    fallback_urls = ["https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=visual&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=weather&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=resource&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=noaa&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=goes&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=gps-ops&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=starlink&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=oneweb&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=iridium&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=iridium-NEXT&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=science&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=geodetic&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=engineering&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=military&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=planet&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=spire&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=tle-new&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=galileo&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=beidou&FORMAT=TLE",
                     "https://celestrak.org/NORAD/elements/gp.php?GROUP=glonass&FORMAT=TLE",]

    try:
        response = requests.get(celestrak_all_url, timeout=20)
    except requests.exceptions.ConnectTimeout:
        print("Could not reach Celestrak — server may be temporarily down. Try again in a few minutes.")
        exit()
    text = response.text.strip()

    if "GP data has not updated" in text:
        print("Main list cached, fetching from multiple group lists instead...")
        text = ""
        for url in fallback_urls:
            r = requests.get(url, timeout=20)
            if "GP data has not updated" not in r.text:
                text += r.text.strip() + "\n"

    lines = text.strip().splitlines()

    # parse all TLEs from the full list
    all_sats = []
    for i in range(0, len(lines) - 2, 3):
        try:
            name = lines[i].strip()
            line1 = lines[i + 1].strip()
            line2 = lines[i + 2].strip()
            if line1.startswith("1") and line2.startswith("2"):
                all_sats.append((name, line1, line2))
        except:
            continue

    print(f"Loaded {len(all_sats)} active satellites.")
    print("A blank map will open — click anywhere to find the 8 nearest satellites.")

    # show blank map and wait for click
    fig, ax = plt.subplots(1, 1, figsize=(16, 8),
                           subplot_kw={"projection": ccrs.PlateCarree()})
    draw_base_map(ax)
    ax.set_title("Click anywhere on the map to find the 8 nearest satellites", fontsize=13)
    plt.tight_layout()

    clicked = []

    def on_click(event):
        if event.inaxes and event.button == 1:
            clicked.append((event.ydata, event.xdata))
            plt.close()

    fig.canvas.mpl_connect("button_press_event", on_click)
    plt.show()

    if not clicked:
        print("No click detected, exiting.")
        exit()

    click_lat, click_lon = clicked[0]
    print(f"\nClicked location: {click_lat:.2f}°, {click_lon:.2f}°")
    print("Calculating positions of all satellites and finding nearest 8...")

    # calculate current position of every satellite and rank by distance
    distances = []
    for name, line1, line2 in all_sats:
        sat_lat, sat_lon = get_current_position(line1, line2)
        if sat_lat is not None:
            dist = haversine(click_lat, click_lon, sat_lat, sat_lon)
            distances.append((dist, name, line1, line2))

    distances.sort(key=lambda x: x[0])

    # deduplicate — skip satellites whose current position is within 100km of one already selected
    deduplicated = []
    for entry in distances:
        dist, name, line1, line2 = entry
        sat_lat, sat_lon = get_current_position(line1, line2)
        too_close = False
        for chosen in deduplicated:
            chosen_lat, chosen_lon = get_current_position(chosen[2], chosen[3])
            if chosen_lat and haversine(sat_lat, sat_lon, chosen_lat, chosen_lon) < 100:
                too_close = True
                break
        if not too_close:
            deduplicated.append(entry)
        if len(deduplicated) == 50:
            break

    nearest = deduplicated

    # calculate ground tracks for the 8 nearest valid satellites
    satellites = []
    for dist, name, line1, line2 in nearest:
        if len(satellites) == 8:
            break
        lats, longs = calculate_track(line1, line2)
        if lats:
            satellites.append({"name": name, "lats": lats, "longs": longs, "dist": dist})

    print("\n8 nearest satellites to your clicked point:")
    for i, sat in enumerate(satellites):
        print(f"  {i+1}. {sat['name']} — {sat['dist']:.0f} km away")

    if len(satellites) < 8:
        print(f"Warning: Only found {len(satellites)} valid satellites near that point.")

    return satellites

# main
print("=== Satellite Ground Track Visualizer ===\n")
print("How would you like to select satellites?")
print("  A — Enter NORAD catalog numbers manually")
print("  B — Click a point on the map to find the 8 nearest satellites")
mode = input("\nEnter A or B: ").strip().upper()

if mode == "A":
    satellites = mode_manual()
elif mode == "B":
    satellites = mode_click()
else:
    print("Invalid choice, exiting.")
    exit()

if not satellites:
    print("No valid satellites to plot.")
    exit()

plot_ground_tracks(satellites)