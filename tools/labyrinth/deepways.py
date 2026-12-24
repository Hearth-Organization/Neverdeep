"""Writes the deepways: the ten ways under the sea that join the seven great labyrinths (data/labyrinths/deepways.json).

python3 deepways.py [neverdeep repo dir]

Which labyrinths join, and how far apart they are, is the approved underworld map's (hearth-workspace
anime-game/notes/world-map/world_map.py, LABYRINTHS and DEEPWAYS); the lengths are worked out the same way, along the
planet's surface. A deepway is thousands of miles long, so nobody walks all of it: the stations are places to play
through (each a floor or part of one), and between two stations the way itself is told as a journey, until it's opened."""
import json, math, os, sys

REPO = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
AT = {"neverdeep": (-12, 26), "cinder-maw": (-136, 22), "sunken-archive": (58, 0), "rootdeep": (146, 55), "coral-vault": (122, -28), "frozen-halls": (-70, 76), "undersky": (-82, -60)}
NAMES = {"neverdeep": "the Neverdeep", "cinder-maw": "the Cinder Maw", "sunken-archive": "the Sunken Archive", "rootdeep": "Rootdeep", "coral-vault": "the Coral Vault", "frozen-halls": "the Frozen Halls", "undersky": "Undersky"}


def miles(a, b):
    (o1, l1), (o2, l2) = AT[a], AT[b]
    p, q, d = math.radians(l1), math.radians(l2), math.radians(o2 - o1)
    return 3959.0 * math.acos(max(-1.0, min(1.0, math.sin(p) * math.sin(q) + math.cos(p) * math.cos(q) * math.cos(d))))


def end(lab, floor, district, gate):
    return {"labyrinth": lab, "floor": f"{lab}-floor-{floor}", "district": district, "gate": gate}


# (name, end, end, how dark, what it's like, who lives there: (family, forms, where), fast way: (name, how, opened by, hours),
#  stations: (share of the way, kind, name, about))
WAYS = [
 ("the Ember Road", end("neverdeep", 5, "the Ash Wastes", "a slag-choked arch behind the Ember Tree"), end("cinder-maw", 3, "the Throne Under the Horns", "a gate of black iron behind the Burning Throne"),
  "red cracks in the walls, dark between them", "A lava tube as wide as a town, cold on its floor and warm on its roof, running west under the ocean. The sea is a sound overhead.",
  [("elementals", ["Fire Elemental", "Lava Elemental"], "wherever a wall is glowing"), ("goblin-kin", ["Pit Imp", "Hellhound Rider"], "the toll camps at the Maw's end"), ("reptiles", ["Ember Scale", "Fire Drake"], "the warm ledges")],
  ("the Slagboats", "Stone barges that ride a channel of molten rock the whole way, hulls kept cool by a ring of rune-stones.", "waking the three furnaces, at the Tollfires, the Cold Forge and Halfway Rock", 9),
  [(0.04, "camp", "Tinder Halt", "The last cool air. Traders wait here until enough of them are going the same way."), (0.17, "collapsed stretch", "the Shut Mile", "The roof came down in one piece; the way on is a crawl round its edge, over bones of a caravan that waited too long."),
   (0.31, "furnace", "the Cold Forge", "The first dead furnace, and a smith's ghost who will only work for someone who can name every tool."), (0.48, "town", "Halfway Rock", "A demon-kept town on a pillar in a lake of fire. Everybody is halfway to somewhere, and nobody asks where."),
   (0.63, "river", "the Slow Red", "A river of fire crossing the road on its own business. Stepping stones, if you're quick."), (0.79, "toll camp", "the Tollfires", "Imps with ledgers. The second furnace is behind the counting-house."), (0.95, "gate", "the Iron Porch", "The Maw's outer guard, more bored than cruel.")]),
 ("the Sandglass Way", end("neverdeep", 15, "the Vault of the Sun", "the Last Door, up the steps at the vault's end"), end("sunken-archive", 2, "the Sand River", "where the sand river goes into the wall"),
  "lamps every mile for the first hundred, then none", "Two carved galleries side by side: in one the sand runs south, in the other it runs north, and has since the city drowned.",
  [("crawlers", ["Sand Scorpion", "Giant Centipede"], "under the moving sand"), ("oddities", ["Hungry Tome", "Ink Stalker"], "the lost book-carts"), ("undead", ["Skeleton Soldier", "Bone Shaman"], "the drowned stretch")],
  ("the Sand Sleds", "Sit down in the right gallery and the sand carries you, faster than a horse, all the way.", "turning the four great glasses, one at each lamp-house, so both rivers run at full speed", 14),
  [(0.05, "camp", "the First Lamp-house", "A keeper, a kettle, and a wall of names of people who said they'd be right back."), (0.18, "library", "the Cart Graveyard", "Ten thousand books the Archive sent north, that never arrived. They have been reading each other."),
   (0.34, "collapsed stretch", "the Choke", "The sand has nowhere to go here but up. You swim it."), (0.5, "sunken town", "Middleglass", "A town built round the great glass where both rivers meet and turn over once a day. The turning is a holiday."),
   (0.66, "river", "the Sweetwater", "Fresh water, cold, crossing under the sand. Fill everything."), (0.82, "camp", "the Last Lamp-house", "Its keeper left the lamp lit and the door open."), (0.96, "gate", "the Reading Gate", "It opens if you read what's carved on it aloud. Most people read it silently first.")]),
 ("the Whale Road", end("neverdeep", 2, "the Chasm of Echoes", "a cold draught at the chasm's far north end"), end("frozen-halls", 2, "the Heart of Winter", "the low arch, behind a curtain of ice"),
  "dark, then blue, as rock gives way to ice", "A smooth round way that something swam, not dug. Halfway along, the walls stop being stone.",
  [("spirits", ["Wandering Ghost", "Banshee"], "the drowned chapels"), ("beasts", ["Snow Hare", "Horned Beast"], "the ice half"), ("sea", ["Great Sea Serpent"], "behind the clear ice, keeping pace")],
  ("the Singing Whale", "An old, blind whale still swims the flooded gallery beside the road; it carries those who know its three notes.", "learning the three notes, one from each drowned chapel's bell", 11),
  [(0.06, "camp", "Candle End", "The last place a candle stays lit without being held."), (0.2, "chapel", "the First Bell", "A chapel under water to its windows. The bell still answers."), (0.37, "river", "the Brine Fall", "The sea found one way in, long ago, and it has been a waterfall ever since."),
   (0.52, "ice", "Where the Stone Stops", "You can see the line. Behind the ice on the left, something large is also going north."), (0.68, "sunken town", "Hollin's Wreck", "A fleet that sank, froze, and was lived in for two hundred years."), (0.84, "collapsed stretch", "the Blue Squeeze", "The ice moves a hand's breadth a year. This year it's nearly shut."), (0.95, "camp", "the Sledge House", "The north folk keep it. There's soup.")]),
 ("the Long Rain", end("neverdeep", 3, "the Moonpool Caverns", "the farthest pool, whose floor is a door"), end("undersky", 2, "the Bottom of the Sky", "a door with rain in it, past the Sky Lake"),
  "grey light from nowhere, for the whole length", "It rains here. Nobody has found where the rain goes up to come down again.",
  [("elementals", ["Water Elemental", "Storm Sprite"], "wherever the rain is hardest"), ("sea", ["Giant Frog", "Storm Eel"], "the flooded levels"), ("monster-folk", ["Harpy", "Thunder Harpy"], "the roosts, from the Kite Stair on")],
  ("the Kite Line", "Canvas gliders that ride the wind the falling rain makes, tower to tower.", "raising the five wind-towers' sails", 16),
  [(0.05, "camp", "the Drying Room", "The first place with a roof under the roof."), (0.16, "river", "the Upside Ford", "The river runs along the ceiling. You ford it by walking under it, with an umbrella."), (0.32, "sunken town", "Puddlewick", "A stilt town of froglets and people, who agree about everything but the frogs' music."),
   (0.47, "collapsed stretch", "the Washed Mile", "The rain has been taking the road away one stone at a time. It's very nearly finished."), (0.6, "tower", "the Kite Stair", "The third wind-tower, and the first harpies: they own the air and want paying in stories."), (0.78, "lake", "the Still", "One round mile where it doesn't rain. Nothing lives here. Don't stay long."), (0.94, "gate", "the Gutter Gate", "All of the rain goes down past it. You go up.")]),
 ("the Rootsand", end("sunken-archive", 3, "the Unnamed Hall", "the blank wall behind the First Archivist's desk"), end("rootdeep", 3, "the Cradle", "the widest bore of all, behind the thing that dug it"),
  "green threads in the sand", "Worm-bored, root-lined: something from the forest has been drinking the desert for a very long time.",
  [("crawlers", ["Cave Crawler", "Stone Eater"], "the bores they made"), ("plants", ["Strangler Fig", "Bark Guard"], "from the halfway mark east"), ("reptiles", ["Cobra", "Lamia"], "the dry nests")],
  ("the Old Worm", "The last of the worms that dug it is tame, slow to anger, and never slow otherwise. It has howdahs.", "feeding it at its three nests, in the right order", 12),
  [(0.05, "camp", "the Well with No Rope", "Bring rope."), (0.21, "nest", "the First Nest", "Eggshells as big as barrels, and somebody has been polishing them."), (0.38, "sunken town", "Amberwell", "Elves and tomb-robbers' grandchildren, living on what the roots bring up."), (0.53, "river", "the Sap Run", "A river as thick as honey and about as fast. You could walk across, if you didn't mind arriving next week."),
   (0.7, "collapsed stretch", "the Knot", "Every root in the way meets here and will not let go."), (0.88, "nest", "the Last Nest", "The worm turns round here, and it takes a while. Have lunch."), (0.97, "gate", "the Bark Door", "It's asleep. Knock softly.")]),
 ("the Drowned Colonnade", end("sunken-archive", 3, "the Drowned Stacks", "under the deepest shelf-hall"), end("coral-vault", 2, "the Dry Court", "behind the high seat"),
  "the sea's own light through a glass roof, by day", "A road of columns on the sea floor under a vault of old glass. Fish swim over you. Four panes have gone, and those halls belong to the fish.",
  [("sea", ["Spider Crab", "Man o' War", "Hunter Shark"], "the flooded halls"), ("undead", ["Rotting Corpse", "Skeleton Knight"], "the toll-houses"), ("sea", ["Mermaid Singer"], "outside the glass, looking in")],
  ("the Tide Coaches", "Shell carriages drawn by sea-horses the height of a house, along the outside of the glass.", "closing the four broken halls' doors so the road can be pumped dry", 8),
  [(0.06, "camp", "the Dry Step", "Everybody stops here to argue about whether to go on."), (0.19, "flooded hall", "the First Pane", "The hole is thirty feet wide. So is the shark."), (0.36, "sunken town", "Glasshaven", "A town under the best of the vault, with gardens. They have not looked up in years."), (0.52, "flooded hall", "the Dark Panes", "Something is lying on the roof here, and has been since before the town."),
   (0.69, "river", "the Outfall", "Fresh water from the desert's bottom meets the sea; the edge between them is a wall you can put your hand through."), (0.86, "collapsed stretch", "the Fallen Vault", "Climb over the glass. Mind the glass."), (0.97, "gate", "the Eye", "Wait for slack water. It comes twice a day, and lasts as long as a song.")]),
 ("the Mangrove Stair", end("rootdeep", 2, "the Seepways", "a wet hollow that tastes of salt"), end("coral-vault", 1, "the Kelp Halls", "the deepest kelp hall, behind the thickest curtain"),
  "bulbs on the root side, jellyfish on the sea side", "Roots go down into salt water and come up as coral. Halfway, it's hard to say which you're climbing.",
  [("plants", ["Alraune", "Thorn Warden"], "the root half"), ("sea", ["Siren", "Giant Crab"], "the coral half"), ("insects", ["Ghost Moth"], "round every bulb")],
  ("the Living Lift", "A single vast vine that grows and shrinks with the tide, one end to the other; you tie yourself on.", "grafting its two halves together, with a cutting from each end", 7),
  [(0.07, "camp", "Saltroot", "The last fresh water, and the first good fish."), (0.24, "sunken town", "the Hanging Moorings", "Boats moored to roots, a mile under any sea they ever sailed."), (0.42, "graft", "the Break", "The great vine's torn ends, a hundred yards apart, still reaching."), (0.55, "river", "the Brack", "Half salt, half sweet. Things from both sides come here to be polite to each other."),
   (0.74, "collapsed stretch", "the Bleached Mile", "Dead coral, white and sharp. Something ate the colour."), (0.93, "camp", "the Pearl Fishers' Loft", "They'll tell you where not to dive. Listen.")]),
 ("the Brimstone Climb", end("cinder-maw", 2, "the Cage Hall", "the cage that is a lift"), end("undersky", 1, "the Rope Ways", "a crack that breathes warm air"),
  "red below, daylight far above", "It goes up for a thousand miles. Lava falls down one side of it, rain down the other, and there's fog where they meet.",
  [("goblin-kin", ["Kobold Miner", "Mine Warden"], "the lower lifts"), ("elementals", ["Steam Spirit", "Wind Elemental"], "the fog"), ("beasts", ["Dusk Wing", "Thunder Wing"], "the upper cliffs")],
  ("the Great Counterweight", "Two stone halls on one chain: as one goes up the other comes down.", "emptying the lava out of the lower hall and the rain out of the upper one", 10),
  [(0.05, "camp", "the Winch-house", "Kobolds. They'll sell you the way up and then the way down."), (0.2, "mine", "the Hanging Seams", "Mines dug straight into the cliff by people who really hated walking."), (0.37, "collapsed stretch", "the Gap", "Where a mile of stair fell off. The new stair is rope."), (0.5, "town", "Fogmarket", "It's on no floor of anything: a market hung on chains in the warm fog, half demons and half harpies."),
   (0.67, "river", "the Rainside Ledge", "You walk behind a waterfall for eleven miles."), (0.83, "roost", "the High Roosts", "Someone up here is teaching bats to carry letters."), (0.96, "gate", "the Warm Crack", "A tight fit, and then the whole sky.")]),
 ("the Grudge", end("cinder-maw", 3, "the Ember Groves", "the one tree that isn't stone"), end("rootdeep", 1, "the Weave", "a burnt knot nobody goes near"),
  "ember-light, then none, then green", "The demons burned a road at the forest from below. The forest has been growing back down it ever since. Neither has stopped.",
  [("plants", ["Oak Treant", "Forest Warden"], "the green end"), ("spirits", ["Lesser Fiend", "Fallen"], "the burnt end"), ("undead", ["Skeleton Warrior", "Doom Knight"], "the Line")],
  ("the Truce Road", "A paved way straight through the Line, with coaches of both make.", "bringing the two generals to the same table, and keeping them there until the soup's done", 13),
  [(0.06, "camp", "the Powder Store", "No fires. A demon will explain this to you at length."), (0.22, "battlefield", "the First Trench", "Fought over so long that it has its own graveyards' graveyards."), (0.41, "sunken town", "Cinderleaf", "Deserters of both sides, three generations in. Best bread on any deepway."), (0.5, "battlefield", "the Line", "It moves nine feet a year, one way or the other. Today it's here."),
   (0.64, "river", "the Quench", "The forest's best weapon, and the demons' best bath."), (0.8, "collapsed stretch", "the Overgrown Mile", "It was open this morning."), (0.95, "camp", "the Wardens' Post", "They'll let you by if you've a leaf in your hat.")]),
 ("the Night Orchard", end("frozen-halls", 2, "the Frost Gardens", "a frost-fern that's warm"), end("rootdeep", 2, "the Bloom Cavern", "a flower that never opened"),
  "the fruit's own light", "The shortest way from ice to forest: an orchard nobody planted, every tree in fruit, and every fruit a small cold lamp.",
  [("insects", ["Moonsilk Moth", "Giant Moth"], "the orchard rows"), ("beasts", ["Moon Rabbit", "Snow Hare"], "under the trees"), ("oddities", ["Sleep Weaver", "Dream Bubble"], "anyone who eats the fruit")],
  ("the Moth Litters", "Silk litters under four giant moths each, lamp to lamp in the dark.", "relighting the orchard's nine dead rows", 9),
  [(0.06, "camp", "the Picker's Hut", "The ladder is out. The basket is full. Nobody's home."), (0.23, "orchard", "the Sweet Rows", "Eat one and you'll dream true. Eat two and you'll sleep a week."), (0.4, "river", "the Milk Stream", "It isn't milk. It's very cold, and it glows."), (0.55, "sunken town", "Lullaby", "Everyone in it is asleep, and the town runs perfectly well."),
   (0.73, "collapsed stretch", "the Windfall", "A whole hill of fallen fruit, all still lit."), (0.94, "gate", "the Shut Flower", "It opens for warmth: a hand will do, if you're patient.")]),
]


def main():
    names = {f["name"] for f in json.load(open(f"{REPO}/data/monsters.json"))["forms"]}
    out = []
    for name, a, b, light, look, lives, fast, stations in WAYS:
        L = miles(a["labyrinth"], b["labyrinth"])
        for fam, forms, _ in lives:
            for f in forms:
                assert f in names, f
        for e in (a, b):
            assert os.path.exists(f"{REPO}/data/labyrinths/{e['floor']}.json"), e
            with open(f"{REPO}/data/labyrinths/{e['floor']}.json") as f:   # the gate itself, on the floors that have it built
                gate = next((w for w in json.load(f).get("ways_down", []) if w.get("deepway") and w["what"] == name), None)
            if gate: e.update(at=gate["at"], facing=gate["facing"])
        assert all(p[0] < q[0] for p, q in zip(stations, stations[1:]))
        out.append({
            "name": name, "joins": [a["labyrinth"], b["labyrinth"]], "ends": [a, b], "miles": round(L), "days_on_foot": round(L / 22),
            "light": light, "look": look, "lives_here": [{"family": f, "forms": m, "where": w} for f, m, w in lives],
            "stations": [{"mile": round(L * s), "kind": k, "name": n, "about": t} for s, k, n, t in stations],
            "fast_way": {"name": fast[0], "how": fast[1], "opened_by": fast[2], "hours": fast[3], "works": "both ways, for good, once opened"},
        })
    pairs = {frozenset(w["joins"]) for w in out}
    assert len(out) == 10 == len(pairs), "one deepway for each pair on the approved map"
    seen = {"neverdeep"}   # and every labyrinth can be reached from every other underground
    for _ in range(7):
        seen |= {x for p in pairs for x in p if p & seen}
    assert seen == set(AT)
    about = ("The deepways: ten ways under the sea floor joining the seven great labyrinths, from the approved underworld map. miles: along the planet's surface. "
             "mile (stations): from the first end. Stations are built to be played through; the miles between them are a journey told, with what lives there met on the way, "
             "until the fast way is opened. ends[].at and facing: where the gate stands, on the floors where it is built (the same gate is in that floor's ways_down). days_on_foot: at 22 miles a day. fast_way.hours: end to end in the game's own time.")
    with open(f"{REPO}/data/labyrinths/deepways.json", "w") as f:
        json.dump({"about": about, "labyrinths": NAMES, "deepways": out}, f, indent=1); f.write("\n")
    for w in out:
        print(f"{w['name']}: {NAMES[w['joins'][0]]} to {NAMES[w['joins'][1]]}, {w['miles']:,} miles, {len(w['stations'])} stations, {w['fast_way']['name']} in {w['fast_way']['hours']} hours")


if __name__ == "__main__":
    main()
