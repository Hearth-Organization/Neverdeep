#!/usr/bin/env python3
"""Homes for the old legends (centaurs, minotaurs, griffins, sphinxes...): a lair or a herd each in the lands that suit them, beside
what `make_lairs.py` and the cities' own drafts put there. Each is set where there's the most room about where it's wanted (the game
settles it on level dry ground). Run again after a change: it takes its own out first, and leaves everything else alone."""
import json, math, pathlib, sys

from make_lairs import FORMS, folk, written

ROOT = pathlib.Path(__file__).resolve().parent.parent
# region: lairs (name, kind, which way from the middle: degrees from east, how far, size, folk), wilds (which way, how far, feet across, folk)
LAND = {
"aurelan-ruhnkar": ([("the Thundering Camp", "warcamp", 100, 11500, 1.2, "Centaur Runner 6, Centaur Archer 5, Centaur Lancer 3, Centaur Stargazer 1, Centaur Khan 1")],
    [(190, 11000, 2000, "Centaur Runner 6, Centaur Scout 4")]),
"aurelan-old-windholt": ([("the Cliff Eyries", "den", 40, 11500, 1.2, "Griffin 4, Griffin Chick 4, Cliff Griffin 2, Golden Griffin 1")],
    [(250, 11500, 1900, "Centaur Scout 5, Centaur Archer 3"), (140, 12500, 1600, "Pegasus 5, Pegasus Foal 2")]),
"aurelan-aerith": ([("the Storm Nest", "den", 280, 12500, 1.2, "Young Griffin 4, Griffin 3, Storm Griffin 1")], [(60, 12500, 1700, "Pegasus 4, Storm Pegasus 1, Pegasus Foal 3")]),
"valdmere-varenhold": ([], [(330, 12500, 1300, "Unicorn 3, Unicorn Foal 2")]),
"valdmere-thornbridge": ([("the Pipers' Hollow", "grove", 200, 11500, 1.0, "Faun 5, Reed Piper 4, Satyr 4, Satyr Dancer 2, Satyr Bard 1")], [(20, 12500, 1600, "Centaur Runner 5, Centaur Lancer 2")]),
"valdmere-highmarch": ([("Talonrock", "den", 90, 11500, 1.1, "Hippogriff 4, Griffin 3, Griffin Fledgling 4, War Griffin 1")], []),
"valdmere-lumen-sancta": ([("the Unfinished Chapel", "ruin", 135, 12000, 1.1, "Gargoyle 5, Rain Spout 5, Gargoyle Sentinel 2, Marble Gargoyle 1")], []),
"valdmere-corvane": ([("the Bell Ruin", "ruin", 230, 12000, 1.0, "Roof Lurker 5, Gargoyle Watcher 3, Bell Gargoyle 1")], []),
"valdmere-kessarion": ([("the Little Maze", "ruin", 300, 12000, 1.3, "Bull-Blooded 5, Minotaur Brawler 4, Minotaur 3, Minotaur Guard 2, Minotaur Chieftain 1")], []),
"valdmere-greywatch": ([("the Boulder-Throwers", "warcamp", 45, 11500, 1.4, "Cyclops 3, Cyclops Shepherd 2, Cyclops Brute 1")], []),
"elunwyr-moonwell": ([("the Glade of Horns", "grove", 60, 11500, 1.1, "Unicorn 4, Unicorn Foal 3, Moon Unicorn 2, Winged Unicorn 1")], [(200, 12000, 1500, "Faun 6, Satyr 3")]),
"elunwyr-thornwood": ([("the Revel", "grove", 250, 11500, 1.1, "Satyr Reveler 5, Satyr Dancer 4, Grove Satyr 3, Faun 5, Satyr Prince 1")], [(80, 13000, 1400, "Black Unicorn 2, Young Unicorn 3")]),
"hrimgard-frostgate": ([("the Yeti Caves", "den", 250, 12500, 1.4, "Yeti 4, Snow Strider 3, Cave Yeti 2, Yeti Chief 1")], []),
"hrimgard-dragonspire": ([("the Shaggy Pass", "den", 100, 12000, 1.4, "Yeti Hunter 4, Yeti 3, Yeti Shaman 1, Avalanche Yeti 1")], [(200, 12500, 1600, "Snow Griffin 3, Griffin Fledgling 2")]),
"hrimgard-skarnheim": ([], [(150, 12500, 1500, "Yeti 3, Snow Strider 2")]),
"kaelthos-verdant-ruins": ([("the One-Eyed Forge", "warcamp", 20, 11500, 1.4, "Cyclops 2, Cyclops Smith 2, Cyclops Forgemaster 1")], []),
"sahrun-qasira": ([("the Riddle Gate", "ruin", 160, 12000, 1.4, "Lesser Sphinx 2, Sphinx 2, Sphinx Guardian 1")], [(60, 12500, 1600, "Gnoll Scavenger 6, Gnoll Hunter 4")]),
"sahrun-sunspire": ([("the Valley of Dust", "graves", 60, 12000, 1.3, "Wrapped One 6, Mummy 5, Mummy Guard 4, Tomb Priest 2, Pharaoh of Dust 1")], [(300, 12500, 1500, "Desert Manticore 2, Young Manticore 3")]),
"sahrun-zahrat": ([("Cackle Camp", "stockade", 130, 11500, 1.1, "Gnoll 7, Gnoll Raider 5, Gnoll Bonepicker 3, Gnoll Flailer 2, Gnoll Packlord 1")], []),
"sahrun-port-ombrel": ([("the Sealed Stair", "graves", 200, 11500, 1.1, "Mummy 5, Tomb Keeper 3, Scarab Priestess 2, Queen of the Sealed Tomb 1")], [(330, 12500, 1500, "Gnoll Hunter 5, Gnoll 3")]),
"sahrun-old-wardens-fort": ([("the Manticore's Shelf", "den", 60, 11500, 1.2, "Manticore Cub 3, Manticore 3, Red Manticore 1")], [(240, 12000, 1600, "Gnoll Raider 5, Gnoll Scavenger 5")]),
"mordessa-azharoth": ([("the Last Gate", "pit", 120, 12000, 1.4, "Hellhound 5, Two-Headed Hound 2, Gate Hound 2, Cerberus 1")], [(300, 12500, 1500, "Hell Pup 6, Ember Hound 4")]),
"mordessa-gorgrath": ([("the Iron Kennels", "stockade", 60, 11500, 1.2, "Hellhound 6, Iron Hound 3, Hellhound Alpha 1")], []),
"mordessa-vel-morrah": ([("the Mothers' Crag", "den", 230, 12000, 1.4, "Lesser Chimera 2, Chimera 2, Ember Chimera 1")], []),
}

# the mazes' own: floor: (one in so many of the bands that wander there, who, what a note says of them)
MAZES = {
"neverdeep-floor-2": (20, ["Bull-Blooded 2"], "somebody who says they know the way"),
"neverdeep-floor-4": (16, ["Minotaur Brawler 1, Bull-Blooded 2", "Minotaur 1"], "hoofprints, going round and round"),
"neverdeep-floor-5": (16, ["Minotaur 2", "Minotaur Axeman 1"], "it has never once been lost"),
"neverdeep-floor-8": (14, ["Minotaur Guard 2", "Maze Warden 1, Minotaur 2"], "a warden walking his round"),
"neverdeep-floor-11": (14, ["Minotaur Berserker 1", "Maze Warden 2"], "the walls shake before you see it"),
"neverdeep-floor-13": (16, ["Iron Horn 1", "Minotaur Lord 1, Minotaur Guard 2"], "horns that scrape both walls"),
"neverdeep-floor-15": (22, ["Minotaur King 1, Maze Warden 2", "Heart of the Maze 1"], "the maze was built round it"),
"sunken-archive-floor-1": (18, ["Mummy 2, Wrapped One 1", "Tomb Scribe 1, Mummy Guard 1"], "a reader who never left"),
"sunken-archive-floor-2": (16, ["Tomb Priest 1, Mummy Guard 2", "Lesser Sphinx 1"], "it asks for the password"),
"sunken-archive-floor-3": (18, ["Undying Pharaoh 1, Mummy Guard 2", "Great Sphinx 1"], "the one all this was written for"),
"frozen-halls-floor-1": (18, ["Yeti 1", "Cave Yeti 1, Snow Strider 1"], "something big, breathing"),
"frozen-halls-floor-2": (18, ["Ice-Mane Yeti 1", "Blizzard Yeti 1"], "the cold comes off it like smoke"),
"cinder-maw-floor-2": (16, ["Hellhound 2", "Two-Headed Hound 1, Ember Hound 2"], "two growls, one shadow"),
"cinder-maw-floor-3": (24, ["Three-Headed Hound 1", "Plague Chimera 1"], "nobody has counted the heads and come back"),
}

def mazes():
    n = 0
    for name, (every, whos, what) in MAZES.items():
        p = ROOT / f"data/labyrinths/{name}.json"
        out, k, inside = [], 0, False
        for line in p.read_text().split("\n"):
            if line.startswith('"'):
                inside = line.startswith('"spawns"')
            if inside and line.startswith("{") and '"folk"' in line:
                tail = line[line.rindex("}") + 1:]
                q = json.loads(line[:line.rindex("}") + 1])
                if q.get("legend"):
                    q["folk"], q["what"] = q["legend"]
                    del q["legend"]
                if not q.get("lair") and not q.get("guardian"):
                    k += 1
                    if k % every == every // 2:
                        q["legend"] = [q["folk"], q.get("what", "")]
                        q["folk"], q["what"] = folk(whos[k // every % len(whos)]), what
                        n += sum(c for _, c in q["folk"])
                line = json.dumps(q, separators=(",", ":"), ensure_ascii=False) + tail
            out.append(line)
        p.write_text("\n".join(out))
    print(f"{n} more in {len(MAZES)} labyrinth floors")

def room(d, x, y):
    """How far a spot is from everything already there (feet)."""
    far = d["half"] - 1200 - max(abs(x), abs(y))
    if far < 0:
        return -1
    gaps = [far + 900]
    for t in d.get("towns", []):
        gaps.append(math.dist((x, y), t["at"]) - t["radius"] * 1.15)
    for l in d.get("lairs", []):
        gaps.append(math.dist((x, y), l["at"]) - 500)
    for w in d.get("wilds", []):
        gaps.append(math.dist((x, y), w["at"]) - w["radius"] * 0.5)
    for k in ("castles", "things", "eggs", "known"):
        for t in d.get(k, []):
            if isinstance(t.get("at"), list) and len(t["at"]) == 2:
                gaps.append(math.dist((x, y), t["at"]) - (700 if k == "castles" else 200))
    return min(gaps)

def place(d, way, far):
    best = None
    for i in range(-24, 25):
        for j in range(-24, 25):
            a = math.radians(way)
            x, y = far * math.cos(a) + i * 200, far * math.sin(a) + j * 200
            r = min(room(d, x, y), 1800) - math.hypot(i, j) * 25
            if best is None or r > best[0]:
                best = (r, round(x), round(y))
    return [best[1], best[2]], best[0]

def main():
    mine = {l[0] for v in LAND.values() for l in v[0]}
    n = 0
    for name, (lairs, wilds) in LAND.items():
        p = ROOT / f"data/world/regions/{name}.json"
        d = json.loads(p.read_text())
        d["lairs"] = [l for l in d["lairs"] if l["name"] not in mine]
        d["wilds"] = [w for w in d["wilds"] if not w.get("legend")]
        d["views"] = [v for v in d["views"] if v.get("lair") not in mine]
        for l, kind, way, far, size, who in lairs:
            at, r = place(d, way, far)
            facing = round(math.degrees(math.atan2(at[0], -at[1])))
            d["lairs"].append({"name": l, "kind": kind, "at": at, "size": size, "facing": facing, "folk": folk(who)})
            i = 1 + max([int(v["name"].split("-")[1]) for v in d["views"] if v["name"].startswith("lair-")] or [0])
            f = 1.15 * size ** 0.5
            d["views"].append({"name": f"lair-{i}", "lair": l, "eye": [round(-34 * f), round(-118 * f), round(30 * f)], "look": [0, 6, 5], "fov": 46})
            n += sum(c for _, c in folk(who))
            if r < 500:
                print(f"{name}: {l} is crowded ({r:.0f} ft of room)")
        for way, far, wide, who in wilds:
            at, r = place(d, way, far)
            d["wilds"].append({"at": at, "radius": wide, "folk": folk(who), "legend": True})
            n += sum(c for _, c in folk(who))
        p.write_text(written(d))
    print(f"{sum(len(v[0]) for v in LAND.values())} lairs and {sum(len(v[1]) for v in LAND.values())} herds, {n} of the old legends in {len(LAND)} regions")
    mazes()

if __name__ == "__main__":
    main()
