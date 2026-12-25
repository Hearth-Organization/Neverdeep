# Neverdeep: the continents, a region at a time

Each file here designs one region of a continent at real 1 to 1 scale (the world is Earth-sized; see
hearth-workspace `anime-game/notes/world-map`). Everything big is placed on purpose in the file: the hills and
ridges, far mountains, rivers, lakes and coast, woods, farmland, roads, towns and villages, castles, mills, farms and
temples. Only the small detail (each field inside the farmland, each tree, each house along a street, the bumps of the
ground) is filled in by rules that follow the design.

Positions are feet east (x) and north (y) of the region's middle; heights are feet (the middle's ground at 0).
`place` is the region's longitude and latitude on the world map.

Draw one with Hearth Engine (branch `hearth/main`, in `hearth-rust`):

    cargo build --release -p hearth-game --example region_view
    target/release/examples/region_view <region.json> <pictures folder> [view,view,...]

The views are the file's own (eye and look: feet east, north, and feet above the ground), plus `map` (straight down
over the whole region). `SIZE=1920x1080` sets the picture size.

`look` picks the continent's palette and ways (valdmere, mordessa, sahrun, elunwyr, kaelthos, hrimgard, aurelan). A few things only some regions use:
`lava` on a river or lake (molten rock in a black gorge), `dunes` (sand seas: height, spacing and the wind's angle),
`mesa` on a ridge (flat tops on cliffs in two tiers; its `sharp` makes the cliffs steeper, near sheer at 1), woods of kind `dead`, `blood`, `palm`, `giant` or `jungle`, `islands` beside the `coast` (each with a `reef` shelf, and `shore` for steep fjord sides), and things of kind `boat`, `pier`, `lighthouse`, `iceberg`, `spire` (the Sunspire, a buried tower about 720 ft tall), `ruins` (broken columns, walls and an arch half sunk in sand), `hold_gate` (a dwarf hold's great carved gate, set into a mountain's foot), `mine`, `everwake` (the great tomb and its court), `wreck` (a ship heeled over on a reef) and `dark_spire` (a demon lord's black horned tower standing alone in a ring of broken stones), and `floating` stones (sky islands: where, size and height in feet, a `shrine` or the sky `temple` on top, a `seed` for their shape). A region can also set `houses` ("stilt": huts on posts; "dwarf": thick-walled stone houses) `wild_trees` (how many lone trees stand on open ground, over the look's own) `stacks` (sea stacks: rock pillars standing out of the sea, where, radius and height in feet) and `marshes` (an outline, the water's `level` in feet, how much is open water as `pools` 0 to 1, and a pool's `size` in feet: the ground breaks into winding pools and channels among tall reed beds, the designed hills stand out of it as islands, dead trees stand drowned in the shallows and stilt huts stand out over them). An area, dune sea or
ridge can carry `label` ([x, y] in feet, or "none") to say where its name goes on the labelled map.

| File | Continent | Region |
| --- | --- | --- |
| valdmere-varenhold.json | Valdmere | Varenhold (the capital of Ostmark) and the Ost valley, 6 by 6 miles |
| mordessa-nyxmoor.json | Mordessa | Nyxmoor (the demon capital) under the Demon Spine, the lava Ember Run and the Cinder Mere, 6 by 6 miles |
| sahrun-qasira.json | Sahrun | Qasira (the desert capital) on the river Sahr, its green fields and palms, the Golden Sea and Red Erg dunes, the Mirror Oasis and the Sandstone Teeth mesas, 6 by 6 miles |
| elunwyr-sylvarith.json | Elunwyr | Sylvarith (the elf capital) among giant trees on Lake Aelune, the Starwood Palace, the Silverwood, the river Lirien, meadows and the Moonfell Hills, 6 by 6 miles |
| kaelthos-corallis.json | Kaelthos | Corallis (the island capital) on its harbour bay under the Firecrown, the Greenmaw jungle, Pearl Isle with its lighthouse, Turtle Key, the Twin Palms and Ember Rock, reefs and lagoons, 6 by 6 miles |
| hrimgard-skarnheim.json | Hrimgard | Skarnheim (the northern capital) at the head of the Hrimfjord between the Frostwall and the Ironbacks, the Jarl's Hall, pine woods, two villages, icebergs at the fjord's mouth, 6 by 6 miles |
| aurelan-ruhnkar.json | Aurelan | Ruhn Kar (the steppe capital, a ring of tents round its walls) on the river Khal, the Khan's Court, the Stone Ring, the Mirror of Heaven lake, the Silver Copse, the Khagan Hills and the floating Sky Stones (the Anvil, the Hanging Isles, the Watcher), 6 by 6 miles |
| valdmere-port-meridia.json | Valdmere | Port Meridia (the chief of the Free Cities of the South) on the Bay of Lanterns: the walled port on its harbour, the Sea Keep on Signal Hill, the Lantern of Gull Head, the Isle of Gulls, the river Meridian, the Olive Hills, terraces and wheat, three villages, at evening, 6 by 6 miles |
| valdmere-silvermere.json | Valdmere | Silvermere and the Highcrags: a long mountain lake between the pine-clad Silverhorns and the Highcrags, Castle Silvermere on its point out into the lake, Lakeholm the walled lake town, Highcrag Abbey on its crag above the Sunward Vines, the Brightwater, the Lakewood and Westwood, Fernby, Vinehollow and Stillwater, 6 by 6 miles |
| mordessa-cinderhold.json | Mordessa | Cinderhold, the fortress city inside the Furnace Caldera: a crater wall broken to the south, the Furnace lava lake, the Slag Run flowing out through the gap, the Ember Throne on the Keep Rock, the Pyre Temple, ash woods and blood-red fields outside, 6 by 6 miles |
| mordessa-marrowfen.json | Mordessa | Marrowfen, the drowned marsh: winding pools and channels among red reed beds for miles, Mirescale the lizardfolk stilt town out on the water, the Sunken Shrine on its hummock, the Drowned Spire (a lone black demon tower), the Bonewood and the Drowned Grove of dead trees standing in the shallows, Gutterholm and the Slow Bleed to the north, 6 by 6 miles |
| sahrun-sunspire.json | Sahrun | Sunspire, the tower of the buried empire, rising 720 ft from a gravel basin ringed by dune seas, with ruined halls, a colonnade and a gate half sunk round it; Dunehold, the walled well town, its oasis and gardens, the Warden's Fort, the Anvil Mesas and the Pillars of Asht, 6 by 6 miles |
| sahrun-zahrat.json | Sahrun | Zahrat in the Red Canyon: the river Zarq winding along the floor of a two-tiered sandstone canyon nearly 1,000 ft deep, palms and garden fields along it, Zahrat the walled canyon city, the Crown Palace across the river, the Temple of the Two Suns, the Kings' Gate ruins, Bab Sufra and Ain Raqa, and the empty plateau above, 6 by 6 miles |
| elunwyr-khazrun.json | Elunwyr | Khazrun Deep, the dwarf hold: a mountain valley under the Anvilhorns, the Hold Gate carved into the mountains' foot, the walled gate town of stone houses, the Deepwater, three mines, the Cold Mirror lake, pine slopes, meadows and barley, two villages, 6 by 6 miles |
| elunwyr-aelindor.json | Elunwyr | Aelindor and the Moonbay: the elves' Isle Palace on a cliff-ringed isle in a sheltered bay, the Moon Cliffs and Pearl Cliffs under giant trees, Lirendel among its great trees on the north shore, the Temple of the Singing Head, the Starfallen Halls, the Silverthread, the Elderwood, Faelwick and Dawnmere, at evening, 6 by 6 miles |
| kaelthos-saltreach.json | Kaelthos | Saltreach, the pirate free port: a stilt town round a sheltered cove with its piers and ships, the Teeth (sea stacks) and wrecks at the cove's mouth, Gallows Fort and the Lamp of Reach on its two headlands, the Tangle jungle, cane fields, Rumhole, Parrot Key and Hangman's Rock, 6 by 6 miles |
| hrimgard-frostgate.json | Hrimgard | Frostgate, the walled town at the head of a snow valley between the Wardens and the Ironfangs, the Gate Hold above it, the frozen Glass Mere with ice floes, the Frost Temple, pine woods, the Frostrun, two villages, and the Dragonspire filling the sky beyond the pass, 6 by 6 miles |
| aurelan-aerith.json | Aurelan | Aerith, the sky temple on a great floating stone above the Sky Pool, reached by the Sky Stair (a spiral of floating stones), Windholt and the Wind Court on the high plain below, the Thread, two tent camps, the Windcut Mesas and the Red Tables, with the Roof of the World beyond, 6 by 6 miles |
| valdmere-everwake.json | Valdmere | The Hush Wood on the Greenmarch Road, at the foot of the Elderwood: Softly, the village that whispers, the Whisper Path under giant trees, and Everwake, the white tomb-fortress in its sunk court, whose great door leads down to `everwake-floor-1`, 6 by 6 miles |
