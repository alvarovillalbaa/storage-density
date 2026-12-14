"""Bound what the rendered Warwick temperature traces display."""

from fractions import Fraction as Q
from itertools import groupby, product


def channel(pixel, rules):
    red, green, blue = pixel
    s, c = rules["surface"], rules["core"]
    if blue-red >= s["min_B_minus_R"] and green-red >= s["min_G_minus_R"] and blue-green >= s["min_B_minus_G"]:
        return "surface"
    if red-green >= c["min_R_minus_G"] and red-blue >= c["min_R_minus_B"]:
        return "core"
    return None


def color_columns(raster, width, panel, plan):
    first, last = plan["cycle_edges_x"][0], plan["cycle_edges_x"][-1]
    radius = plan["horizontal_radius_px"]
    columns = {x:{"core":[], "surface":[]} for x in range(first-radius,last+radius)}
    top, bottom = panel["y_scan_inclusive"]
    for x, bands in columns.items():
        for y in range(top, bottom+1):
            at = (y*width+x)*3
            role = channel(raster[at:at+3],plan["color_rules"])
            if role:
                bands[role].append(y)
    return columns


def bound(ys, anchors40, anchors25, padding):
    limits = min(ys)-padding, max(ys)+padding
    values = [40-Q(15*(y-top),bottom-top) for y,top,bottom in product(limits,anchors40,anchors25)]
    return min(values),max(values)


def overlap_envelopes(columns, panel, plan):
    radius, pad = plan["horizontal_radius_px"],plan["vertical_padding_px"]
    first,last = plan["cycle_edges_x"][0],plan["cycle_edges_x"][-1]
    output = {}
    for x in range(first,last):
        neighbors = [columns[j] for j in range(x-radius,x+radius+1)]
        if not all(v for item in neighbors for v in item.values()):
            continue
        output[x] = {role:bound([y for item in neighbors for y in item[role]],panel["forty_C_y"],panel["twenty_five_C_y"],pad)
                     for role in ("core","surface")}
    return output


def assess(envelopes, first, last, threshold, uncertainty, tick_seconds):
    counts = {"jointly_legible":0,"witness_columns":0}
    hit = []
    for x in range(first,last):
        y = envelopes.get(x)
        if y is None:
            continue
        counts["jointly_legible"] += 1
        core_low = y["core"][0]-uncertainty
        surface_high = y["surface"][1]+uncertainty
        if surface_high < threshold < core_low:
            counts["witness_columns"] += 1
            hit.append((x,core_low,surface_high))
    runs = []
    for _, group in groupby(enumerate(hit),key=lambda row: row[1][0]-row[0]):
        rows = [pod for _,pod in group]
        lo,hi = rows[0][0], rows[-1][0]
        runs.append({"visible_centers_x":[lo,hi],"lower_display_span_s":(hi-lo)*tick_seconds,
                     "minimum_core_lower_C":min(c for _,c,_ in rows),
                     "maximum_surface_upper_C":max(s for _,_,s in rows),
                     "largest_lower_core_minus_surface_K":max(c-s for _,c,s in rows)})
    return {"window_x":[first,last],**counts,"intervals":runs}
