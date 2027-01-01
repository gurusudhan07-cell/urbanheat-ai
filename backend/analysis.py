import math
R = 6371007.181  # MODIS sinusoidal sphere radius (m)

def pixel_center(g, i):
    row, col = divmod(i, g["ncols"])
    cs = float(g["cellsize"])
    x = float(g["xllcorner"]) + (col + .5) * cs
    y = float(g["yllcorner"]) + (g["nrows"] - row - .5) * cs
    lat = y / R
    return math.degrees(lat), math.degrees(x / (R * math.cos(lat)))

def mean_pixels(g, scale, valid):
    """Average each pixel over all dates, skipping fill and cloud values."""
    out = []
    for values in zip(*(s["data"] for s in g["subset"])):
        good = [v * scale for v in values if valid(v)]
        out.append(sum(good) / len(good) if good else None)
    return out

def build_cells(lst_grid, ndvi_grid, top=0.15):
    lst = mean_pixels(lst_grid, 0.02, lambda v: v > 0)
    ndvi = mean_pixels(ndvi_grid, 0.0001, lambda v: v > -2000)
    points = [(pixel_center(ndvi_grid, i), v) for i, v in enumerate(ndvi) if v is not None]
    cells = []
    for i, kelvin in enumerate(lst):
        if kelvin is None:
            continue
        lat, lon = pixel_center(lst_grid, i)
        _, v = min(points, key=lambda p: (p[0][0] - lat) ** 2 + (p[0][1] - lon) ** 2)
        if v < 0:  # water
            continue
        cells.append({"lat": round(lat, 4), "lon": round(lon, 4),
                      "lst": round(kelvin - 273.15, 1), "ndvi": round(v, 2)})
    return score(cells, top)

def score(cells, top=0.15):
    if not cells:
        return []
    def norm(k):
        lo, hi = min(c[k] for c in cells), max(c[k] for c in cells)
        return lambda c: (c[k] - lo) / (hi - lo or 1)
    heat, green = norm("lst"), norm("ndvi")
    cut = sorted((c["lst"] for c in cells), reverse=True)[max(1, round(len(cells) * top)) - 1]
    for c in cells:
        c["score"] = round(100 * (0.6 * heat(c) + 0.4 * (1 - green(c))))
        c["hotspot"] = c["lst"] >= cut
    return sorted(cells, key=lambda c: -c["score"])

def combine(days, night):
    """days: {year: cells}; night: cells for the latest year. The latest year is the base."""
    key = lambda c: (c["lat"], c["lon"])
    past = {y: {key(c): c for c in cells} for y, cells in days.items()}
    dark = {key(c): c["lst"] for c in night}
    base = days[max(days)]
    for c in base:
        found = {y: past[y][key(c)] for y in sorted(past) if key(c) in past[y]}
        c["history"] = {str(y): v["lst"] for y, v in found.items()}
        c["hot_years"] = sum(v["hotspot"] for v in found.values())
        c["night"] = dark.get(key(c))
    return base
