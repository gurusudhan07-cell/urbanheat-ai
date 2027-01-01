from analysis import build_cells, score

def test_hotter_and_less_green_ranks_first():
    out = score([{"lst": 30, "ndvi": .6}, {"lst": 40, "ndvi": .1}])
    assert out[0]["lst"] == 40 and out[0]["score"] == 100 and out[0]["hotspot"]

def test_scaling_and_clouds():
    g = {"ncols": 2, "nrows": 1, "cellsize": 926.6, "xllcorner": 8690000, "yllcorner": 1450000}
    lst = {**g, "subset": [{"data": [15500, 0]}, {"data": [0, 0]}]}
    ndvi = {**g, "subset": [{"data": [3000, 3000]}]}
    out = build_cells(lst, ndvi)
    assert len(out) == 1 and out[0]["lst"] == 36.9 and out[0]["ndvi"] == 0.3
