#!/usr/bin/env python3
"""Hidden things for those who look: which one, about where (feet), which way it faces, and who (if anyone) is at it.
Chosen by hand; run again after a change: it writes `eggs` and their views into data/world/regions/*.json and leaves
everything else alone. What each one looks like is Hearth Engine's `lairs/eggs.rs`."""
import json, pathlib, sys

from make_lairs import ROOT, folk, written

# how far across the ground each takes up, feet
WIDE = {"mausoleum": 79, "kicked-wall": 98, "bath-house": 62, "walking-house": 36, "sword-field": 59, "twin-kings": 112, "arena": 98,
    "leaf-stop": 23, "lone-door": 13, "sun-hat": 10, "cord-shrine": 30, "great-slab": 16, "star-marble": 13, "noodle-cart": 15,
    "glowing-box": 13, "owl-post": 10, "hot-spring": 28, "hundred-floors": 79, "guardian": 16, "cabbages": 16, "fallen-one": 16,
    "training-post": 16, "red-scarf": 10, "lost-signs": 16}

# region: name, what, about where (feet), facing, seed, folk
LAND = {
"valdmere-varenhold": [
    ("the Sleeping House", "walking-house", (9200, -6900), 20, 1, ""),
    ("the Corded Shrine", "cord-shrine", (-6400, 9600), 0, 1, ""),
    ("the Tomb Below", "mausoleum", (12200, 11200), 30, 1, "Bone Knight 2, Specter 1"),
    ("the Marble of Valdmere", "star-marble", (-12400, -12200), 0, 0, ""),
    ("the Spilled Cart", "cabbages", (2500, -6200), 60, 1, ""),
    ("the Lone Door", "lone-door", (5200, 11600), 0, 1, ""),
    ("the Three Posts", "training-post", (-5600, -11800), 0, 1, ""),
    ("the Owl Post", "owl-post", (-2400, 7800), 0, 1, ""),
],
"valdmere-silvermere": [
    ("the Silver Baths", "hot-spring", (6400, -5600), 0, 1, "Slime 3, Bubble Slime 1"),
    ("the Upended Cart", "cabbages", (-5600, 4200), -40, 2, ""),
    ("the Fallen Knight's Mark", "fallen-one", (-9800, -1800), 0, 1, ""),
    ("the Late Cart", "noodle-cart", (4600, 7600), 15, 1, ""),
],
"valdmere-port-meridia": [
    ("the Hat on the Post", "sun-hat", (-5200, -1600), 0, 1, ""),
    ("the Humming Box", "glowing-box", (8200, 4200), 0, 1, ""),
    ("the Harbor Noodles", "noodle-cart", (-3600, 5400), 0, 2, ""),
    ("the Shut Door", "lone-door", (11800, 8600), 30, 2, ""),
],
"elunwyr-sylvarith": [
    ("the Waiting Bench", "leaf-stop", (-6800, 3600), 0, 1, ""),
    ("the Marble of Elunwyr", "star-marble", (12600, 12400), 0, 1, ""),
    ("the Kind Stone", "guardian", (3800, 12200), 0, 1, "Moon Rabbit 3"),
    ("the Crossed Signs", "lost-signs", (7400, 3800), 0, 1, ""),
],
"elunwyr-aelindor": [
    ("the Nest-Keeper", "guardian", (-11800, 6800), 30, 2, ""),
    ("the Second Bench", "leaf-stop", (6200, 7600), -20, 2, ""),
    ("the Quiet Pool", "hot-spring", (-7600, 8200), 0, 2, "Shrine Fox 1, Moon Rabbit 2"),
],
"elunwyr-khazrun": [
    ("the Slab", "great-slab", (-11600, 11200), 0, 1, ""),
    ("the Beaten Posts", "training-post", (6800, 9800), 20, 2, ""),
    ("the Dwarves' Dip", "hot-spring", (11200, 9600), 0, 3, ""),
],
"hrimgard-frostgate": [
    ("the Kicked Wall", "kicked-wall", (6200, 9800), 0, 1, ""),
    ("the Marble of Hrimgard", "star-marble", (12600, 12600), 0, 2, ""),
    ("the Red Scarf", "red-scarf", (-4600, -5200), 0, 1, ""),
    ("the Steaming Hollow", "hot-spring", (-8200, 9600), 0, 4, "Snow Hare 3"),
],
"hrimgard-skarnheim": [
    ("the Second Hole", "kicked-wall", (-6200, 4200), -30, 2, ""),
    ("the Snowed-In Box", "glowing-box", (11200, 8600), 0, 2, ""),
    ("the Way Everywhere", "lost-signs", (-5200, -8800), 0, 2, ""),
],
"kaelthos-corallis": [
    ("the Lamplit Baths", "bath-house", (-3800, 5200), 0, 1, "Lantern Spirit 3, Frogman 2"),
    ("the Marble of Kaelthos", "star-marble", (12600, 8000), 0, 3, ""),
    ("the Island Hat", "sun-hat", (800, 10200), 0, 2, ""),
],
"kaelthos-saltreach": [
    ("the Overgrown Guardian", "guardian", (5200, 5600), 0, 3, ""),
    ("the Beach Noodles", "noodle-cart", (-6400, 1800), 0, 3, ""),
    ("the Jungle Door", "lone-door", (-8600, 4600), 0, 3, ""),
],
"sahrun-qasira": [
    ("the Broken Ring", "arena", (6200, 11600), 0, 1, ""),
    ("the Marble of Sahrun", "star-marble", (-12600, -12400), 0, 4, ""),
    ("the Box in the Dunes", "glowing-box", (-11800, 11800), 0, 3, ""),
],
"sahrun-sunspire": [
    ("the Hill of Swords", "sword-field", (6200, -6400), 0, 1, ""),
    ("the Lost Swordsman's Signs", "lost-signs", (-6200, 4600), 0, 3, ""),
],
"sahrun-zahrat": [
    ("the Swords in the Red Sand", "sword-field", (5600, 6200), 0, 2, ""),
    ("the Canyon Slab", "great-slab", (-6800, -4600), 0, 2, ""),
],
"aurelan-ruhnkar": [
    ("the Two Kings", "twin-kings", (-7600, 7600), 0, 1, ""),
    ("the Marble of Aurelan", "star-marble", (12600, -12200), 0, 5, ""),
    ("the Steppe Noodles", "noodle-cart", (5600, 2600), 0, 4, ""),
],
"aurelan-aerith": [
    ("the Hundred Floors", "hundred-floors", (6200, -7400), 0, 1, ""),
    ("the Owls' Rest", "owl-post", (-6400, -4600), 0, 2, ""),
    ("the Long Fall", "fallen-one", (4800, 4800), 0, 2, ""),
],
"mordessa-cinderhold": [
    ("the Ember Baths", "hot-spring", (-6200, 3800), 0, 5, "Fire Newt 3"),
    ("the Marble of Mordessa", "star-marble", (12600, -12200), 0, 6, ""),
    ("the Iron Slab", "great-slab", (6200, 11800), 0, 3, ""),
],
"mordessa-nyxmoor": [
    ("the Black Mausoleum", "mausoleum", (5600, -5800), 0, 2, "Death Knight 1, Bone Knight 2"),
    ("the Scarf on the Moor", "red-scarf", (-5600, 9800), 0, 2, ""),
    ("the Night Door", "lone-door", (7600, 2800), 0, 4, ""),
],
"mordessa-marrowfen": [
    ("the Bog Bench", "leaf-stop", (4600, 3800), 0, 3, ""),
    ("the Fen House", "walking-house", (-4200, 9800), 0, 2, ""),
],
}

if __name__ == "__main__":
    for name, eggs in LAND.items():
        p = ROOT / f"data/world/regions/{name}.json"
        d = json.loads(p.read_text())
        d["eggs"] = [{"name": n, "kind": f"egg:{k}", "at": list(at), "size": round((WIDE[k] / 85) ** 2, 3), "facing": f, "seed": s, "folk": folk(w) if w else []} for n, k, at, f, s, w in eggs]
        d["views"] = [v for v in d["views"] if not v["name"].startswith("egg-")]
        for i, (n, k, *_) in enumerate(eggs, 1):
            far = max(WIDE[k] * 2.1, 21) if k != "hundred-floors" else 700
            up = {"hundred-floors": 120, "twin-kings": 45, "bath-house": 34, "mausoleum": 34, "walking-house": 14, "kicked-wall": 40, "arena": 90}.get(k, far * 0.28)
            aim = {"hundred-floors": 260, "twin-kings": 48, "bath-house": 32, "mausoleum": 20, "walking-house": 18, "kicked-wall": 25}.get(k, 4)
            d["views"].append({"name": f"egg-{i}", "lair": n, "eye": [round(-far * 0.42), round(-far), round(up)], "look": [0, 0, aim], "fov": 48})
        p.write_text(written(d))
    print(f"{sum(map(len, LAND.values()))} hidden things of {len({e[1] for v in LAND.values() for e in v})} kinds in {len(LAND)} regions")
