# Neverdeep: the world between the great cities

The design for everything outside the 18 regions built by hand: the great roads and sea routes, what stands along them,
the great landmarks, and the rules the wilderness grows from. Positions are **[latitude, longitude]**, distances are
miles and feet. The planet is a ball 3,959 miles in radius; a straight leg between two points is straight in latitude
and longitude.

`python3 tools/check_world.py` checks all of it against the world map's own coastlines and prints the totals;
`--map plan.jpg` also draws it over the map.

| Continent | Roads | Road miles | Places by hand | Places from rows | Landmarks |
| --- | --- | --- | --- | --- | --- |
| Valdmere | 17 | 26,513 | 262 | 1,119 | 20 |
| Mordessa | 7 | 11,601 | 115 | 213 | 20 |
| Sahrun | 8 | 8,783 | 139 | 193 | 20 |
| Elunwyr | 6 | 6,815 | 142 | 183 | 20 |
| Aurelan | 5 | 5,354 | 96 | 109 | 20 |
| Kaelthos | 6 | 5,153 | 116 | 137 | 20 |
| Hrimgard | 4 | 4,154 | 54 | 71 | 20 |
| All | 53 | 68,374 | 924 | 2,025 | 140 |

Plus 15 sea routes (68,451 miles), 22 harbors and 40 bands of wilderness.

## Settle these first

1. **Settled (Dec 24): the nine region files below now have the approved map's places.** They had put their city somewhere else. Their `place` is
   [longitude, latitude] (so the engine reads it). Read that way, Zahrat's is on Valdmere and Aelindor's is in the open
   sea. This plan uses the approved map's places for all 18 (`cities` in great-roads.json, `at`); where a region file
   differs it's under `region_file_says`. The files to change, if the map stands:

   | City | Region file, as latitude, longitude | The map and this plan |
   | --- | --- | --- |
   | Cinderhold | 34, -120 | 12, -122 |
   | Marrowfen | 26, -128 | -6, -110 |
   | Sunspire | -30, 62 | -14, 62 |
   | Zahrat | 22, 18 | 4, 52 |
   | Khazrun Deep | 58, 148 | 46, 162 |
   | Aelindor | -30, 96 | 40, 110 |
   | Saltreach | -12, 134 | -16, 146 |
   | Frostgate | 80, 70 | 73, -112 |
   | Aerith | -60, -60 | -48, -50 |

2. **Five harbor cities are inland on the map** (Port Meridia, Corallis, Saltreach, Aelindor, Skarnheim), 300 to 700
   miles from the sea, though their regions have a coast. `sounds` in great-roads.json gives each a long arm of the sea,
   3,320 miles of them in all, about 16 miles wide. They are not on the approved map: the owner should see them. The
   other way is to move those five cities to the shore. The sea routes of those cities use them, and the check lets
   ships sail in them.
3. **The map stands several cities on its mountain ranges** (Port Meridia and Corallis at 9,000 to 11,000 feet, Vel
   Morrah at 17,000), while their regions are near sea level. The ground round a region has to come down to the region's
   own `base`.

## The files

### great-roads.json
- `cities`: the 18 built ones and 18 more of the map's that the roads reach (`built: false`: Lumen Sancta, Kessarion,
  Corvane, Gorgrath and the rest), with people and a line each.
- `harbors`: the quay (`at`, on land) and the water off it (`water`).
- `sounds`: the arms of the sea, as above.
- `roads`: `points`, `miles`, `kind` (paved, dirt, mountain, sand, ice, sea) and `why`. The ends that meet a region give
  its own road and the spot in feet where that road crosses the region's edge (`from_region_road`, `to_region_road`), or
  the region road's last point where it stops inside (Corallis, Saltreach's roads and Skarnheim's). `joins_at_start` and
  `joins_at_end` name the great road a branch leaves or meets. `crossings` lists the named bridges, ferries, passes,
  tunnels and the causeway with the mile; a pass's `map_height_ft` is the map's ground there.
- How they were laid: the way-points were chosen by hand (passes, lakes to go round, the towns already on the map); a
  route finder then wound each road between them through the map's lower ground and away from the shore.
- **The engine**: lay each road along its points as a ribbon, widths as in the regions (paved 24 to 28 feet, mountain and
  dirt 12 to 14). Points are about 25 miles apart, so add small bends between them that follow the ground. Cut passes
  and tunnels into the land. Build a bridge wherever a road meets smaller water that the rules put in. Sea routes are for
  ships, fast travel and the map: nothing to build but the sounds.

### road-places.json
- `places`: 924, each placed and written one by one: the first 500 miles of every road out of all 18 built cities, and
  beyond that every pass, every crossing of a river or lava flow the map draws, and the map's own towns the roads run
  through. `at` is the spot on the road at `mile`.
- `rows` (`"row": true`): 224 rules for the other stretches, which make 2,025 more places, 361 of them towns. `names`
  has first and last parts for 15 peoples. `row_rule` says how a row becomes places. **These are not written by hand:**
  they have a kind, a spot and a name, and no story. Only a third of all the places (924 of 2,949) are truly by hand.
- Spacing: beds are 22 to 23 miles apart in Valdmere, Elunwyr and Kaelthos, and where a shrine or ruin stands between two
  the gap reaches 44 to 47, so a bed is never more than a day's walk off. Sahrun 29 (where the wells are), Aurelan 28 (a
  day in the saddle), Hrimgard 36 (a day by sledge), Mordessa 40 (ash, lava and poor soil; few live there, and they travel
  by night). Real towns are usually about 100 miles apart. Some gaps are wider: up to about 195 in Valdmere, 250 in Sahrun, 280 in
  Hrimgard and 390 over Mordessa's high passes; the Watch Road (503 miles of mountain) has none.
- **The engine**: make each place when the player comes near, from `kind`, `people` and `look` (the building style of its
  land); `about` is for the map, signs and what people say. Seed each from its `id` so it never changes.

### wilds.json
- 40 `bands`, 4 to 7 a continent, in order: the first whose `where` holds is the one; the last is the default.
  `where_rule` explains the tests. The check proves that every bit of each continent falls in one.
- `ground` colors with shares of 1, `trees` per acre, `flowers`, `rocks`, `rivers per 100 sq mi`, `hills` (height and
  spacing, each a low and a high, in feet), `herds` (animals per square mile), `monsters` (family and track from
  data/monsters.json, levels, groups per square mile), `landmarks` (what may stand there, one per so many square miles)
  and `weather` (percent of days).
- **The engine**: blend two bands over 5 to 10 miles at their edges, keep monsters 1,000 feet or so off the great roads
  by day, and grow everything from the planet's own fixed noise, so it's the same each visit. Small islands off a
  continent use its default band.

### landmarks.json
- 140, 20 a continent, each with a place, size in feet, a look and one secret. `height_ft` 0 means flat or going down.
- **The engine**: each needs a builder by `kind` (giant tree, titan's bones, sunken city, floating rocks and so on); clear
  the wild ground around it; the big ones should show from tens of miles off. Several are as tall as mountains and rise
  above the map's own heights: use the landmark's size.

## Weak spots
- Every name here that isn't on the world map or in a region is a draft for the owner.
- The roads follow the map's heights, which are coarse; a pass may need nudging once the real ground is there.
- Two map names were already used up by regions: the map's Dunehold castle is "the Old Wardens' Fort" here and its
  Windholt is "Old Windholt".
- The cities not built yet have a line each and no design.
