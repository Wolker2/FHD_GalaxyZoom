"""Static contract checks for AModGalaxyLite GAI names, AbsPos/localPos anchoring,
off-screen hiding, fallback projection, and getMapRect bounds.
No real Rangers.exe process is started by these checks.
"""
import re
from pathlib import Path


def is_our_overlay(name):
    if re.fullmatch(r"RedRing\d{1,5}", name):
        return True
    if re.fullmatch(r"BlackHole\d{1,5}", name):
        return True
    return bool(re.fullmatch(r"[ldacp]{2,5}\d{1,5}", name))


def get_map_rect(abs_pos, size, hit_rect):
    if 200 <= size[0] <= 8192 and 150 <= size[1] <= 8192:
        return (abs_pos[0], abs_pos[1], abs_pos[0] + size[0], abs_pos[1] + size[1])
    if hit_rect[2] - hit_rect[0] >= 200 and hit_rect[3] - hit_rect[1] >= 150:
        return hit_rect
    return None


def sync_overlay(ov, parent_abs, map_rect, stars_now, zoom, center):
    if zoom <= 1.0001:
        return (ov["base_local"][0], ov["base_local"][1], True)
    star = stars_now.get(ov["star_id"]) if ov["star_id"] >= 0 else None
    map_w = map_rect[2] - map_rect[0]
    map_h = map_rect[3] - map_rect[1]
    if star is not None:
        want_x = star[0] + ov["dx"]
        want_y = star[1] + ov["dy"]
    else:
        px = ov["base_rel"][0] * zoom + map_w * (0.5 - center[0] * zoom)
        py = ov["base_rel"][1] * zoom + map_h * (0.5 - center[1] * zoom)
        want_x = round(px) + map_rect[0]
        want_y = round(py) + map_rect[1]
    target_local = (want_x - parent_abs[0], want_y - parent_abs[1])
    sz = ov["size"]
    inside = (
        (ov["star_id"] < 0 or star is not None)
        and want_x - sz[0] // 2 >= map_rect[0] + 1
        and want_y - sz[1] // 2 >= map_rect[1] + 1
        and want_x + (sz[0] + 1) // 2 <= map_rect[2] - 1
        and want_y + (sz[1] + 1) // 2 <= map_rect[3] - 1
    )
    return (target_local[0], target_local[1], inside)


for label in ("RedRing0", "RedRing200", "BlackHole152", "lp1", "ldacp5"):
    assert is_our_overlay(label)
for nonmarker in ("Map", "ButExit", "PathCurPos", "Distance", "gs_45", "MarkerScreen"):
    assert not is_our_overlay(nonmarker)

# 1. getMapRect uses true 1150x786 AModGalaxyLite size even if HitTestBounds is clipped
assert get_map_rect((384, 99), (1150, 786), (384, 99, 1200, 800)) == (384, 99, 1534, 885)
# Vanilla map rect preserved
assert get_map_rect((162, 70), (700, 628), (162, 70, 862, 698)) == (162, 70, 862, 698)

# 2. Off-screen star (missing from stars_now) MUST hide the overlay instead of leaving it frozen
map_rect = (384, 99, 1534, 885)
parent_abs = (384, 99)
ov = {"star_id": 42, "dx": 15, "dy": -14, "base_local": (400, 300), "base_rel": (400, 300), "size": (20, 20)}
_, _, vis_offscreen = sync_overlay(ov, parent_abs, map_rect, {}, 2.0, (0.5, 0.5))
assert vis_offscreen is False

# 3. Visible zoomed star moves overlay directly to star + offset (zero drift)
lx, ly, vis_on = sync_overlay(ov, parent_abs, map_rect, {42: (900, 440)}, 2.0, (0.5, 0.5))
assert (lx, ly, vis_on) == (900 + 15 - 384, 440 - 14 - 99, True)

# 4. Returning to x1 restores exact original local coordinates and visibility
lx1, ly1, vis1 = sync_overlay(ov, parent_abs, map_rect, {42: (784, 399)}, 1.0, (0.5, 0.5))
assert (lx1, ly1, vis1) == (400, 300, True)

# 5. Unmatched overlay (star_id == -1) still projects mathematically instead of staying frozen
ov_free = {"star_id": -1, "dx": 0, "dy": 0, "base_local": (575, 393), "base_rel": (575, 393), "size": (32, 32)}
fx, fy, fvis = sync_overlay(ov_free, parent_abs, map_rect, {}, 2.0, (0.5, 0.5))
assert (fx, fy, fvis) == (575, 393, True)

print("AModGalaxyLite v0.1.8 overlay recognition, AbsPos math, off-screen hiding & getMapRect PASS")
