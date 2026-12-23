#!/usr/bin/env python3
"""Where the monsters live: every region's lairs (each named, its own kind, its own folk) and the herds and packs out in
the open. Chosen by hand to fit each land; run again after a change: it writes `lairs`, `wilds` and their views into
data/world/regions/*.json and leaves everything else alone. Every form's name is checked against data/monsters.json."""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FORMS = {f["name"]: f["size_ft"] for f in json.loads((ROOT / "data/monsters.json").read_text())["forms"]}

def folk(s):
    """'Goblin 9, Goblin Chief 1' -> [["Goblin", 9], ...]"""
    out = []
    for part in s.split(","):
        name, _, n = part.strip().rpartition(" ")
        if name not in FORMS:
            sys.exit(f"no form called {name!r}")
        out.append([name, int(n)])
    # (the biggest last: it gets the lair's best place)
    return sorted(out, key=lambda f: FORMS[f[0]])

def written(d):
    """One thing to a line, as the regions are kept."""
    j = lambda v: json.dumps(v, ensure_ascii=False)
    each = lambda v: "[\n" + ",\n".join("  " + j(i) for i in v) + "\n ]" if isinstance(v, list) and v and isinstance(v[0], dict) else j(v)
    return "{\n" + ",\n".join(f" {j(k)}: {each(v)}" for k, v in d.items()) + "\n}\n"

# region: (lairs: name, kind, about where (feet), size, facing, folk), (wilds: about where, feet across, folk)
LAND = {
"valdmere-varenhold": ([
    ("Crooktooth Stockade", "stockade", (-9800, -5200), 1.2, 25, "Goblin 9, Goblin Scrapper 5, Goblin Raider 4, Goblin Shaman 1, Goblin Boss 1, Pack Wolf 3"),
    ("the Tusk of Gorram", "warcamp", (10400, 6800), 1.3, -40, "Orc Brawler 8, Orc Warrior 7, Orc Raider 5, Orc Berserker 2, Orc Shaman 1, Orc Captain 1, Ogre 2"),
    ("Greyfang Den", "den", (-11200, 7600), 1.0, 60, "Grey Wolf 6, Young Wolf 3, Wolf Pup 4, Alpha Wolf 1"),
    ("the Toadstool Ring", "grove", (7600, -9800), 1.0, 0, "Mushroom Folk 7, Puffball 5, Glowcap 5, Spore Walker 2, Fungal Knight 1"),
    ("Saint Orlan's Rest", "graves", (-4200, 11200), 1.0, 10, "Skeleton 6, Rattling Bones 4, Zombie 4, Ghost 2, Skeleton Knight 1"),
    ("the Dripping Pools", "pool", (3200, -12200), 1.0, 0, "Slime 7, Soft Slime 4, Acid Slime 3, Bubble Slime 3, King Slime 1, Slime Maiden 1, Slime Dancer 1"),
    ("the Webwood", "web", (12600, -3600), 1.0, 90, "Spider 6, Web Spinner 4, Orb Weaver 2, Weaver Spider 1"),
], [((-7000, -9000), 1500, "Horned Rabbit 9, Red Fox 3"), ((8600, 1800), 1400, "Slime 8, Soft Slime 4"), ((-12200, 1200), 1600, "Grey Wolf 5, Horned Rabbit 6"), ((1500, 9600), 1500, "Bee 5, Honey Bee 5, Sprout 4"), ((6000, 12000), 1500, "Horned Charger 4, Spike Hare 6")]),
"valdmere-silvermere": ([
    ("Rattlepot Camp", "warren", (9800, 6200), 1.0, -30, "Ratling 7, Rat Scout 6, Giant Rat 5, Ratkin Alchemist 1, Ratkin Chief 1"),
    ("the Drowned Reeds", "reeds", (-8600, -8800), 1.0, 20, "Lizardman Hunter 7, Lizardman Warrior 4, Frogman 4, Lizardman Spearmaster 1"),
    ("Hobfell", "warcamp", (-10800, 7400), 1.0, 45, "Hobgoblin 7, Hob Soldier 6, Bugbear 3, Hob Veteran 2, Hob Captain 1"),
    ("the Mirror Stones", "ruin", (8200, -10400), 1.0, 0, "Clay Golem 3, Stone Golem 2, Wisp 5, Living Armor 2, Rune Golem 1, Undine 2, Water Maiden 1"),
    ("Foxbarrow", "den", (12400, -1600), 0.8, 90, "Red Fox 5, Fox Kit 5, Two-Tail 2, Three-Tail 1"),
    ("the Silver Hive", "hive", (-3600, 12000), 1.0, 0, "Worker Ant 9, Ant Soldier 5, Fire Ant 3, Ant Captain 1"),
], [((-6000, -12000), 1500, "Swamp Frog 6, Giant Frog 2"), ((6800, 11200), 1500, "Horned Rabbit 8, Snow Hare 4"), ((-12600, 200), 1500, "Pack Wolf 6"), ((2600, -13000), 1300, "Moth 5, Firefly 6")]),
"valdmere-port-meridia": ([
    ("the Salt Widow", "wreck", (-9400, -1200), 1.0, 0, "Shore Crab 7, Rock Crab 4, Hermit Crab 3, Giant Crab 1"),
    ("Cutpurse Hollow", "stockade", (9600, 7600), 1.0, -35, "Goblin Sneak 7, Goblin Cutthroat 5, Goblin 5, Goblin Assassin 1, Goblin Chief 1"),
    ("the Lantern Stones", "ruin", (-7800, 10400), 1.0, 20, "Lantern Spirit 6, Candle Spirit 4, Haunted Armor 3, Iron Sentinel 1"),
    ("Mossback Glen", "grove", (6200, 12200), 1.0, 0, "Mandrake 5, Sprout 6, Snapper Plant 3, Venus Trap 2"),
    ("the Rabbit King's Knoll", "den", (12200, 1400), 0.8, 70, "Horned Rabbit 9, Spike Hare 5, Jackalope 2, Al-miraj 1, Bunnykin 3, Bunnykin Duelist 2, Moon Dancer 1"),
], [((-11200, 5200), 1500, "Horned Rabbit 7, Red Fox 3"), ((3400, 9600), 1400, "Slime 7, Twin Slime 4"), ((10600, 11600), 1500, "Grey Wolf 5"), ((-2600, 13200), 1500, "Beetle 5, Bumblebee 6")]),
"elunwyr-sylvarith": ([
    ("the Thornmaw", "grove", (-9800, 7600), 1.2, 20, "Thorn Vine 5, Bramble Crawler 4, Thorn Wolf 4, Venus Trap 3, Strangler Vine 1"),
    ("the Silkveil", "web", (10400, 8800), 1.2, -40, "Silk Spider 6, Weaver Spider 4, Phase Spider 3, Arachne 1"),
    ("the Fallen Observatory", "ruin", (-11600, -4600), 1.0, 60, "Arcane Golem 2, Rune Golem 2, Glow Wisp 6, Living Book 4, Spellbook 2"),
    ("Moonfox Barrow", "den", (6800, -11800), 1.0, 0, "Moon Fox 3, Fox Fire Kit 5, Four-Tail 2, Kitsune 1, Fox Priestess 1, Shrine Keeper 2, Fox Sage 1"),
    ("the Mothlight Ring", "grove", (-3400, -13200), 1.0, 0, "Lamp Moth 6, Moon Moth 3, Glowcap 6, Glowcap Colony 2"),
], [((-6200, 11800), 1600, "Moon Hare 8, Silver Hare 4"), ((9200, -6800), 1600, "Leaf Sprite 5, Blossom Sprite 5"), ((-12800, 2200), 1500, "Sapling 5, Twig Walker 3, Young Tree 2"), ((12400, 3600), 1500, "Fox Spirit 4, Spirit Lights 5")]),
"elunwyr-aelindor": ([
    ("the Hollow Pines Web", "web", (-9200, -4200), 1.0, 40, "Orb Weaver 5, Jumping Spider 5, Blink Weaver 2, Half-Spider 1"),
    ("the Pearl Wreck", "wreck", (9600, 2200), 1.0, 0, "Pearl Spirit 3, Hermit Crab 5, Spider Crab 4, Iron Crab 1"),
    ("the Listening Stones", "ruin", (-10600, 11200), 1.0, 0, "Song Spirit 4, Guiding Light 5, Granite Golem 2, Rune Golem 1, Dryad 3, Grove Keeper 2, Forest Lady 1"),
    ("Briarhold", "grove", (10800, 11600), 1.1, -20, "Briar 5, Briar Beast 4, Thorn Wolf 3, Cactus Guard 2, Thorn Warden 1"),
], [((-13000, 1400), 1500, "Moon Rabbit 8"), ((6400, 12800), 1500, "Shrine Fox 3, Ember Fox 3"), ((-5200, 12600), 1500, "Moon Moth 4, Bee 6"), ((12800, 3400), 1200, "Crab 6, Shore Crab 5")]),
"elunwyr-khazrun": ([
    ("Tallowdeep", "diggings", (-7600, 6800), 1.2, 30, "Kobold 8, Kobold Miner 6, Kobold Digger 4, Kobold Trapper 2, Mine Warden 1"),
    ("the Ironback Pit", "hive", (8600, 5200), 1.1, -30, "Iron Beetle 5, Stag Beetle 4, Rhino Beetle 4, Goliath Beetle 1"),
    ("Grumblestone", "warcamp", (-9800, -9600), 1.1, 45, "Ogre 4, Ogre Brute 2, Troll 3, Orc Brawler 6, Stone Troll 1"),
    ("the Quarrymen", "ruin", (9400, -8200), 1.0, 0, "Pebble 6, Rock Sprite 4, Boulder 2, Stone Golem 2, Granite Golem 1"),
    ("the Coalbat Den", "den", (-3800, -13200), 1.0, 20, "Cave Bat 7, Giant Bat 3, Fang Bat 4, Storm Bat 1"),
], [((5200, -3800), 1500, "Rock Lizard 6, Monitor Lizard 3"), ((-12400, 1400), 1500, "Ram Hare 6, Crag Horn 2"), ((12400, 200), 1500, "Dire Wolf 5"), ((3600, 11600), 1300, "Clockwork Mouse 5, Clockwork Spider 3")]),
"hrimgard-frostgate": ([
    ("Hrothgar's Boast", "warcamp", (-9200, 4600), 1.2, 40, "Orc Warrior 7, Orc Raider 5, Frost Giant 1, Orc Berserker 3, Orc Captain 1"),
    ("the White Den", "den", (8800, -3600), 1.1, -60, "Dire Wolf 5, Thunder Wolf 3, Storm Fang 1, Wolf Pup 3"),
    ("the Snowblind Barrow", "graves", (-6800, -9600), 1.0, 10, "Skeleton Soldier 6, Skeleton Warrior 3, Cold Ghost 3, Bone Hound 3, Frost Lich 1"),
    ("the Rime Ring", "ruin", (9800, -11200), 1.0, 0, "Frost Mote 6, Snowflake Spirit 5, Ice Spirit 2, Frost Elemental 1"),
    ("Drakefall", "hoard", (-11800, 11400), 1.0, 30, "Sky Wyvern 1, Wyrmling 4, Little Drake 2, Kobold Dragon-Priest 1, Kobold 4"),
], [((4600, -5400), 1600, "Snow Hare 8, Frost Hare 5"), ((-12600, -3200), 1600, "Dire Wolf 5"), ((12600, 5200), 1500, "Horned Beast 4, Crag Horn 2"), ((-2600, -13200), 1500, "Snow Hare 6, Young Wolf 3")]),
"hrimgard-skarnheim": ([
    ("the Broken Longship", "wreck", (8600, 3400), 1.0, -20, "Iron Crab 4, Rock Crab 5, Shore Crab 4, Boulder Crab 1"),
    ("Trollhaug", "warcamp", (-9600, 8800), 1.2, 30, "Troll 4, Cave Troll 2, Stone Troll 1, Goblin Raider 6, Goblin Scrapper 5"),
    ("the Wolfwood Den", "den", (-10800, -5600), 1.0, 70, "Hunting Wolf 6, Howler 2, Gale Runner 1, Wolf Pup 3"),
    ("Hel's Doorstep", "graves", (7200, 11600), 1.1, 0, "Bone Knight 3, Skeleton Guard 5, Wraith 2, Banshee 1, Bone Wolf 3, Death Knight 1"),
    ("the Icewives' Ring", "ruin", (-3400, -12400), 1.0, 0, "Ice Spirit 4, Snowflake Spirit 6, Glacier Spirit 1, Blizzard Spirit 1, Snow Maiden 3, Ice Witch 2, Frost Queen 1"),
], [((11800, -5200), 1500, "Snow Hare 8, Red Fox 3"), ((-13000, 2600), 1500, "Hunting Wolf 5"), ((1800, 12600), 1500, "Horned Beast 4, Behemoth Calf 1"), ((4200, -7600), 1300, "Harpy Chick 4, Harpy 3")]),
"kaelthos-corallis": ([
    ("the Smugglers' Bones", "wreck", (12400, 8800), 1.0, 0, "Crab 6, Spider Crab 4, Hermit Crab 4, Giant Crab 1, Mermaid 2, Siren 1"),
    ("the Greenmaw", "grove", (-5400, 1800), 1.1, -20, "Snapper Plant 5, Venus Trap 3, Pitcher Maw 1, Poison Frog 5, Mandrake 3"),
    ("Croakholm", "reeds", (-1200, 8600), 1.0, 0, "Frogman 6, Frog Warrior 5, Frog Ranger 2, Giant Frog 3, Frog Sage 1"),
    ("the Coilstone", "ruin", (-1700, -15300), 0.9, 30, "Viper 5, Cobra 4, Hooded Serpent 2, Naga Warrior 1"),
], [((3600, 4200), 1200, "Gecko 6, Chameleon 4"), ((-12200, 200), 1000, "Shore Crab 7"), ((1200, 7000), 900, "Bee 6, Dragonfly 5"), ((9800, -4600), 700, "Crab 6")]),
"kaelthos-saltreach": ([
    ("Deadman's Berth", "wreck", (6800, -1400), 1.0, 0, "Skeleton 6, Rattling Bones 4, Skeleton Guard 3, Rock Crab 4, Phantom Lancer 1"),
    ("the Tangle's Heart", "web", (7600, 8600), 1.1, -30, "Wolf Spider 6, Jumping Spider 4, Black Widow 1, Trapdoor Spider 2"),
    ("Snapjaw Reeds", "reeds", (-7200, 7800), 1.0, 20, "Lizardman Hunter 7, Lizardman Spearmaster 2, Swamp Champion 1, Lizardman Warrior 4"),
    ("the Parrot-Feather Stockade", "stockade", (2600, 11400), 1.0, 0, "Goblin 7, Goblin Raider 5, Goblin Hexer 2, Goblin Lord 1"),
], [((9800, 3600), 1300, "Gecko 6, Chameleon 3, Poison Frog 4"), ((-10400, -1200), 900, "Crab 7"), ((-3200, 9600), 1300, "Dragonfly 6, Beetle 4"), ((-11000, -11600), 700, "Shore Crab 6")]),
"sahrun-qasira": ([
    ("the Stinging Court", "den", (-9400, 6200), 1.0, 40, "Sand Scorpion 6, Rock Scorpion 4, Armored Scorpion 2, Deathstalker 1"),
    ("Dustfang Camp", "warcamp", (9600, 7800), 1.0, -40, "Hobgoblin 7, Hob Soldier 5, Bugbear 2, Hobgoblin Warlord 1, Hell Scout 2"),
    ("the Tomb of the Ninth King", "graves", (-10200, -8200), 1.2, 20, "Skeleton Warrior 5, Skeleton Mage 3, Shambler 4, Grave Wraith 2, Bone Necromancer 1"),
    ("the Whispering Pillars", "ruin", (8400, -9600), 1.1, 0, "Mud Golem 3, Brick Golem 2, Gust 5, Wind Sprite 3, Whirlwind 1"),
], [((-5200, 11200), 1700, "Sand Scorpion 6, Spined Lizard 4"), ((11800, 600), 1700, "Monitor Lizard 5, Snake 5"), ((3200, -12800), 1700, "Cactus Guard 4, Spine Cactus 2"), ((-13000, -1600), 1600, "Locust 7, Locust Swarm 2")]),
"sahrun-sunspire": ([
    ("the Glass Sting", "hive", (9200, 6600), 1.0, -30, "Fire Ant 9, Bulldog Ant 5, Ant Sergeant 2, Ant General 1"),
    ("the Sunless Tomb", "graves", (-9600, 8200), 1.1, 30, "Rattling Bones 6, Skeleton Knight 2, Ghoul 4, Specter 1, Lich Apprentice 1"),
    ("the Hooded Steps", "ruin", (-8800, -8600), 1.0, 0, "Cobra 6, King Cobra 1, Pit Viper 4, Hooded Serpent 2"),
    ("Sandjaw's Hoard", "hoard", (10800, -9200), 1.0, -20, "Fire Drake 1, Little Drake 3, Wyrmling 3, Rock Lizard 4"),
], [((3800, 11800), 1700, "Sand Scorpion 5, Scorpion 5"), ((-12800, 600), 1700, "Spined Lizard 5, Monitor Lizard 3"), ((12800, 1200), 1600, "Snake 6, Viper 3"), ((-2600, -12600), 1500, "Spine Cactus 3, Cactus Guard 3")]),
"sahrun-zahrat": ([
    ("the Red Canyon Diggings", "diggings", (-8800, 7200), 1.1, 30, "Kobold 7, Kobold Digger 5, Kobold Sapper 3, Kobold Chief 1, Fire Newt 3"),
    ("the Oasis Below", "pool", (9800, -5600), 1.0, 0, "Mirror Gel 3, Gold Slime 1, Bubble Slime 5, Puddle 4, Rain Spirit 2"),
    ("the Basilisk's Table", "den", (8600, 9200), 1.0, -30, "Basilisk 1, Fire Newt 5, Salamander 4, Rock Lizard 4"),
    ("the Buried Library", "ruin", (-9200, -8600), 1.0, 0, "Living Book 6, Spellbook 3, Grimoire 1, Clay Golem 2, Scroll Swarm 1, Archive Keeper 1, Glass Witch 1"),
], [((-3400, -12800), 1600, "Snake 6, Gecko 5"), ((12800, 2800), 1600, "Scorpion 6, Sand Scorpion 4"), ((-12800, 600), 1500, "Locust 7"), ((2800, 12600), 1500, "Monitor Lizard 4, Spined Lizard 4")]),
"aurelan-ruhnkar": ([
    ("the Red Horsetail", "warcamp", (-9800, -3600), 1.3, 60, "Orc Raider 7, Orc Warrior 6, Orc Champion 2, Orc Warlord 1, Blood Shaman 1, Dire Wolf 4"),
    ("the Wind's Teeth", "ruin", (9800, 8200), 1.1, 0, "Wind Sprite 5, Whirlwind 2, Wind Elemental 1, Storm Sprite 2, Boulder 3"),
    ("Longtooth Den", "den", (10600, -5200), 1.0, -60, "Pack Wolf 6, Hunting Wolf 3, Alpha Wolf 1, Wolf Pup 4, Wolfkin 3, Wolfkin Hunter 2, Pack Chieftain 1"),
    ("the Grass Hives", "hive", (-4200, 11200), 1.0, 0, "Hornet 5, Giant Hornet 2, Worker Bee 7, War Hornet 1, Hive Guard 3, Hive Princess 1"),
], [((4600, 6800), 2000, "Horned Charger 7, Horned Beast 3"), ((-12600, 4600), 1800, "Jackalope 5, Spike Hare 6"), ((3200, -9200), 1800, "Horned Charger 5"), ((12800, 12000), 1600, "Harpy Fledgling 4, Harpy 4, Wind Harpy 1")]),
"aurelan-aerith": ([
    ("the Harpies' Stair", "den", (7600, 6800), 1.2, -40, "Harpy 6, Harpy Hunter 3, Harpy Chick 4, Storm Harpy 1, Harpy Queen 1"),
    ("the Fallen Skystone", "ruin", (-9800, 4800), 1.1, 30, "Granite Golem 2, Rune Golem 2, Thunder Spirit 2, Breeze 6, Mountain Spirit 1, Angel 2, Sky Maiden 1"),
    ("Thunderhoof", "stockade", (9600, -10800), 1.1, 0, "Goblin Rider 5, Wolf Rider 3, Goblin 7, Pack Wolf 5, Goblin Warchief 1"),
    ("the Pilgrims' Bones", "graves", (-8600, -7600), 0.9, 20, "Lost Soul 4, Wandering Ghost 3, Skeleton 5, Grave Warden 1"),
], [((2800, -6800), 1900, "Horned Charger 6, Spike Hare 5"), ((-12800, 600), 1700, "Thunder Horn 2, Horned Beast 4"), ((12600, 1200), 1600, "Jackalope 6"), ((1800, 12200), 1500, "Harpy Fledgling 4, Wind Sprite 5")]),
"mordessa-cinderhold": ([
    ("the Brimstone Stair", "pit", (8200, 5600), 1.2, -40, "Imp 7, Fire Imp 5, Lesser Demon 3, Hell Scout 2, Brimstone Knight 1, Demon 3, Demon Knight 1, Archdemon 1"),
    ("the Slag Nest", "hoard", (-10200, 8600), 1.1, 30, "Magma Drake 1, Lava Newt 5, Magma Salamander 3, Fire Newt 4"),
    ("Cinderjaw Warcamp", "warcamp", (9800, -4200), 1.2, -70, "Orc Berserker 5, Orc Warrior 6, Red Oni 1, Blood Shaman 2, Orc High Warlord 1"),
    ("the Boiling Pools", "pool", (-9600, -7200), 1.0, 0, "Bile Slime 6, Corrosive Slime 4, Ember 6, Flame Sprite 3, Glutton Slime 1"),
], [((3600, 9800), 1600, "Fire Newt 6, Ember Newt 4"), ((-12400, 1800), 1500, "Shadow Wolf 5"), ((1400, -8600), 1500, "Ember 6, Spark 5"), ((12400, 10200), 1500, "Fire Ant 7, Bulldog Ant 3")]),
"mordessa-nyxmoor": ([
    ("the Court of Rust", "graves", (-9200, 5800), 1.2, 40, "Rusted Armor 4, Haunted Armor 3, Dullahan 1, Shade 4, Banshee 1"),
    ("the Eyeless Pit", "pit", (9400, 7200), 1.1, -30, "Evil Eye 3, Watcher Eye 4, Peeper 5, Gazer 1, Imp 4"),
    ("the Widow's Parlor", "web", (-10400, -6800), 1.2, 60, "Widow Spider 5, Black Widow 2, Widow Matriarch 1, Spider 6, Dark Elf 3, Dark Elf Scout 2, Spider Knight 1"),
    ("the Crimson Court", "ruin", (12000, -2600), 1.2, 0, "Fledgling Vampire 3, Vampire 3, Vampire Knight 2, Vampire Noble 2, Vampire Baron 1, Vampire Duke 1"),
    ("Gnawbone", "warren", (8800, -9400), 1.1, -20, "Ratkin 6, Ratkin Thief 4, Ratkin Plaguebearer 2, Plague Rat 6, Ratkin Lord 1"),
], [((3400, 11200), 1500, "Shadow Wolf 5, Dusk Stalker 1"), ((-3200, -11800), 1500, "Night Moth 5, Ghost Moth 3"), ((12800, 400), 1500, "Shadow 5, Long Shadow 3"), ((-13000, 11400), 1300, "Giant Bat 5, Vampire Bat 5")]),
"mordessa-marrowfen": ([
    ("Mudgullet", "reeds", (-6800, 5600), 1.1, 20, "Lizardman Warrior 7, Swamp Champion 2, Lizardman Spearmaster 3, Bullfrog 3"),
    ("the Rot Garden", "graves", (7800, 6400), 1.1, -30, "Zombie 7, Bloated Zombie 4, Plague Zombie 3, Corpse Brute 1, Ghoul 4, Night Walker 2"),
    ("the Fever Ring", "grove", (-7600, -7800), 1.1, 0, "Mold Crawler 5, Spore Walker 4, Rotwood 2, Fungal Lord 1, Pitcher Maw 2"),
    ("the Tar Mothers", "pool", (8200, -7600), 1.0, 0, "Tar Slime 6, Gloom Slime 4, Night Gel 3, Trap Ooze 2, Void Slime 1"),
], [((2200, 10400), 1500, "Swamp Frog 6, Poison Frog 5"), ((-11800, 800), 1500, "Gnat Cloud 3, Firefly Swarm 3"), ((11600, 600), 1500, "Pit Viper 5, Giant Centipede 2"), ((1200, -11200), 1500, "Plague Rat 7, Rot Rat 3")]),
}

def main():
    total = kinds = 0
    seen = set()
    for name, (lairs, wilds) in LAND.items():
        p = ROOT / f"data/world/regions/{name}.json"
        d = json.loads(p.read_text())
        d["lairs"] = [{"name": n, "kind": k, "at": list(at), "size": s, "facing": f, "folk": folk(w)} for n, k, at, s, f, w in lairs]
        d["wilds"] = [{"at": list(at), "radius": r, "folk": folk(w)} for at, r, w in wilds]
        views = [v for v in d["views"] if not v["name"].startswith("lair-")]
        for i, l in enumerate(d["lairs"], 1):
            far = 1.6 if l["kind"] in ("warcamp", "hoard") else 1.15
            far *= l["size"] ** 0.5
            views.append({"name": f"lair-{i}", "lair": l["name"], "eye": [round(-34 * far), round(-118 * far), round(30 * far)], "look": [0, 6, 5], "fov": 46})
            views.append({"name": f"lair-{i}-near", "lair": l["name"], "eye": [-5, -29, 7.5] if l["kind"] == "ruin" else [-13, -40, 8.5], "look": [3, 8, 3.5], "fov": 58})
        d["views"] = views
        p.write_text(written(d))
        for w in d["lairs"] + d["wilds"]:
            for n, c in w["folk"]:
                total += c
                seen.add(n)
    missing = {q.stem for q in (ROOT / "data/world/regions").glob("*.json")} - set(LAND)
    if missing:
        sys.exit(f"no lairs for {sorted(missing)}")
    print(f"{sum(len(v[0]) for v in LAND.values())} lairs, {sum(len(v[1]) for v in LAND.values())} herds and packs, {total} monsters of {len(seen)} forms in {len(LAND)} regions")

if __name__ == "__main__":
    main()
