"""Writes Neverdeep's monster list (data/monsters.json): every form you can start as or evolve into.

Each family has a depth (12 to 20 stages) and several lineages (tracks). A track is a ladder of named forms (rungs);
between rungs it grows through titled forms (Greater, Elder, Ancient, ...), so every stage of every track is its own
form. Every time you evolve you get 2 or 3 choices: keep to your track, or cross to a neighbouring track that shares
a role (some crossings need a deed). On top of every evolution the player picks an Aspect (fire, frost, storm, venom,
shadow, holy, blood, arcane, nature). Sizes in feet.

Format per family: "depth N", then "track Name|roles|flags" lines (flags: S = you can start on it), each followed by
its rungs "Name|body|size|skill; skill; skill|flags" (flags: H human-like, so the creator styles its look; towns
a/h/f/x = accepted/hidden/feared/hunted; !deed = needs a deed to reach)."""
import json, re, sys

ASPECTS = {
    'fire': ('flame skin, burns what it hits', 'frost'), 'frost': ('ice armor, slows what it hits', 'fire'),
    'storm': ('lightning speed, chain shocks', 'earth'), 'venom': ('poison in every attack', 'holy'),
    'shadow': ('stealth, strikes from darkness', 'holy'), 'holy': ('light, heals itself, hurts undead', 'shadow'),
    'blood': ('drains life, grows with kills', 'holy'), 'arcane': ('spell power, mana shields', 'iron'),
    'nature': ('regrowth, poison resistance, plant allies', 'fire'),
}
TIERS = ['', 'Greater', 'Elder', 'Ancient', 'Exalted', 'Mythic', 'Primeval', 'Eternal', 'Divine', 'Transcendent', 'Absolute']

def level_of(stage):
    """The level a stage opens at (stage 1 is the start)."""
    return 5 * (stage - 1)

FAMILIES = {}
FAMILIES['ooze'] = """
depth 20
links Jelly>Sticky Swarm, Acid>Shadow Swarm, Metal>Sticky Acid, Shadow>Acid Sticky, Swarm>Jelly Acid, Sticky>Jelly Metal
track Jelly|swift caster|S
 Slime|blob|1|absorb; squeeze through gaps; split|
 Bubble Slime|blob|2|float; burst; carry others|
 Prism Slime|blob|4|refract light; beams; split colors|
 Slime Maiden|humanoid|5.5|shape-shift; charm; copy a skill|H h
 Slime Sovereign|humanoid|6.5|any shape; rule slimes; copy any skill|H h !rule a slime kingdom
track Acid|brute|S
 Acid Slime|blob|1|absorb; acid touch; melt armor|
 Great Slime|blob|4|engulf; absorb; bounce|
 Devouring Slime|blob|8|devour; copy a skill; grow|
 Demon Slime|blob|15|devour; demon magic; copy any skill|
 Primordial Ooze|blob|60|first life; make slimes; unkillable| !absorb 100 kinds of monster
track Metal|tank swift|S
 Metal Slime|blob|1|absorb; hard shell; flee fast|
 Iron Jelly|blob|5|steel skin; reflect blows; heavy|
 Slime Knight|humanoid|6|jelly armor; reform; sword of goo|H f
 Ooze Colossus|blob|25|engulf a house; tidal body; regrow|
track Shadow|stealth|S
 Shadow Ooze|blob|1|absorb; hide in shadow; drain|
 Phantom Gel|blob|5|turn invisible; pass under doors; poison|
 Void Slime|blob|8|swallow magic; drain mana; phase|
 Abyss Ooze|blob|20|swallow light; drain souls; phase|
track Swarm|swarm caster|
 Swarm Slime|blob|1|split into many; rejoin; overwhelm|
 Hive Ooze|blob|10|bud children; share their eyes; swarm|
 King Slime|blob|9|crown; command slimes; crush|
 Slime Lord|humanoid|6|shape-shift; copy any skill; absorb|H h
track Sticky|stealth tank|
 Sticky Slime|blob|3|web glue; trap; climb walls|
 Mimic Slime|blob|2|copy a shape; disguise; absorb|
 Gel Weaver|blob|6|glue webs; snare armies; climb|
"""
FAMILIES['crawlers'] = """
depth 16
links Weaver>Hunter, Stinger>Coil Hunter, Coil>Stinger, Colony>Stinger, Hunter>Weaver Stinger
track Weaver|stealth caster|S
 Spider|crawler|1|webs; poison bite; climb walls|
 Weaver Spider|crawler|4|threads that cut; webs; poison|
 Phase Spider|crawler|5|blink; webs between worlds; poison|
 Arachne|half-spider|8|webs; poison; thread magic|H f
 Silk Empress|half-spider|9|thread magic; puppet foes; webs|H f
track Stinger|tank brute|S
 Scorpion|crawler|1|stinger; burrow; hard plates|
 Armored Scorpion|crawler|6|plates; crush claws; stinger|
 Deathstalker|crawler|8|stinger; burrow; death venom|
 Scorpion Knight|half-scorpion|8|stinger lance; plate armor; burrow|H f
track Coil|swift brute|S
 Centipede|serpent|2|many legs; paralyze bite; coil|
 Giant Centipede|serpent|14|coil; paralyze; tunnel|
 Bone Centipede|serpent|18|bone armor; coil; tunnel|
 Earth Wyrm Centipede|serpent|60|swallow; tunnel mountains; poison|
track Colony|swarm tank|S
 Ant|crawler|1|carry ten times its weight; call the colony; acid spray|
 Ant Soldier|crawler|4|mandibles; acid; dig|
 Ant General|crawler|7|command; acid; war cry|
 Ant Queen|humanoid|6|command the colony; build; acid|H f
 Hive Sovereign|humanoid|7|one mind with the colony; build cities; acid|H f !found a colony of 1000
track Hunter|swift stealth|
 Jumping Spider|crawler|2|leap; pounce; keen eyes|
 Trapdoor Spider|crawler|3|burrow; ambush; snap|
 Mantis Blade|crawler|7|scythe arms; lightning cuts; hide|
 Widow Matriarch|crawler|8|brood; venom; webs|
 Spider Queen|crawler|20|brood; webs; mind threads| !lead a nest
"""
FAMILIES['undead'] = """
depth 18
links Bone>Gravemage Vermin, Gravemage>Bone Blood, Rot>Hunger, Hunger>Rot Blood, Vermin>Bone, Blood>Hunger Gravemage
track Bone|tank brute|S
 Skeleton|skeleton|6|wear any armor; rebuild from bones; no breath|
 Skeleton Knight|skeleton|6.5|armor; death charge; raise bones|
 Death Knight|skeleton|7.5|death blade; undead steed; fear|
 Dread Champion|skeleton|8|cursed greatsword; fear; unbreakable|
track Gravemage|caster|
 Skeleton Mage|skeleton|6|dark bolt; bone shield; raise bones|
 Lich|skeleton|6.5|dark magic; phylactery; raise the dead|
 Elder Lich|skeleton|7|the highest magic; aura of death; command undead|H h
 Death Emperor|skeleton|8|rule the dead; death magic; time stop|H h !keep a kingdom of the dead
track Rot|brute swarm|S
 Zombie|humanoid|6|hard to kill; infecting bite; strength|
 Plague Zombie|humanoid|6|plague cloud; burst; infect|
 Flesh Golem|humanoid|10|stitched strength; slam; unfeeling|
 Plague Lord|humanoid|8|plague; command zombies; rot|
track Hunger|swift brute|S
 Ghoul|humanoid|5.5|eat to heal; paralyze claws; see in the dark|
 Ghoul Stalker|humanoid|5.5|stalk; leap; paralyze|
 Ghoul Lord|humanoid|7|devour; pack of ghouls; rot|
 Corpse Eater King|humanoid|8|devour to grow; command ghouls; rot aura|
track Vermin|swarm stealth|S
 Bone Rat|small-beast|1|tiny; gnaw; swarm|
 Bone Hound|beast|4|bone fangs; pack; track|
 Bone Dragon Hatchling|dragon|12|bone breath; flight; fear|
 Bone Dragon|dragon|50|bone breath; flight; fear|
 Dread Wyrm|dragon|90|death breath; shadow flight; raise armies| !slay a living dragon
track Blood|stealth human caster|S
 Vampire Spawn|humanoid|5.5|drink blood; mist step; charm|H h
 Vampire|humanoid|6|blood magic; bats; charm|H h
 Vampire Countess|humanoid|6|blood magic; charm; mist|H h
 True Ancestor|humanoid|6|blood magic; walk in sunlight; command vampires|H h
"""
FAMILIES['spirits'] = """
depth 15
links Light>Pack Fallen, Haunt>Noise Fallen, Noise>Haunt Pact, Fallen>Haunt Pact, Pact>Noise Fallen, Pack>Light
track Light|caster swift|S
 Wisp|spirit|1|light; float; lure|
 Lantern Spirit|spirit|2|bright light; guide; burn|
 Grave Warden|spirit|9|guard the dead; chains; heal|
 Angel|winged-humanoid|6|white feathered wings; holy light; flight|H a !save a town
 Seraph|winged-humanoid|7|six wings; judgment; holy fire|H a !be forgiven by a god
track Haunt|stealth|S
 Ghost|spirit|5|pass through walls; possess; chill touch|
 Wraith|spirit|7|drain life; shadow step; possess|
 Specter|spirit|8|fear; possess; drain|
 Nightmare|spirit|10|walk in dreams; fear; feed on terror|
track Noise|caster brute|S
 Poltergeist|spirit|3|throw things; invisible; scare|
 Banshee|spirit|6|death wail; float; foresee death|
 Storm Spirit|spirit|7|lightning; fly; scream|
 Haunt Lord|spirit|8|haunt a house; many ghosts; fear|
 Ghost Emperor|spirit|12|command every ghost; possess an army; fear|
track Fallen|human caster|
 Shade|spirit|6|hide in shadow; drain; copy shapes|
 Fallen Angel|winged-humanoid|6|black feathered wings; dark light; flight|H f
 Spirit Lord|humanoid|6|command spirits; possess; float|H h
track Pact|human brute|
 Phantom Knight|spirit|7|ghost blade; pass through; charge|
 Demon|winged-humanoid|7|horns and wings; hellfire; contracts|H x
 Demon King|winged-humanoid|8|hellfire; command demons; contracts|H x
track Pack|swarm swift|
 Will-o-Pack|spirit|1|many lights; lure; swarm|
 Spirit Fox|spirit|4|illusions; fox fire; float|
 Sky Choir|spirit|6|a hundred voices; song magic; float|
"""
FAMILIES['goblin-kin'] = """
depth 14
links Tribe>Hob Knife Hex, Hob>Tribe, Tunnels>Tribe Hex, Hex>Tribe Infernal, Infernal>Hex, Knife>Tribe Hob
track Tribe|swarm stealth|S
 Goblin|small-humanoid|3|tribe; traps; scavenge|
 Goblin Rider|small-humanoid|3|ride a wolf; spear; raid|
 Goblin Lord|humanoid|7|command; build a village; war|
 Goblin King|humanoid|7|rule goblin nations; diplomacy; war|H f !unite three tribes
track Hob|brute tank|
 Hobgoblin|humanoid|6|weapons; war cry; drill|
 Bugbear|humanoid|7|ambush; great club; strength|
 Hobgoblin Warlord|humanoid|7.5|drill troops; siege; war cry|
 Oni|humanoid|7.5|horns; great strength; thunder|H f
 Oni Lord|humanoid|9|thunder; great strength; rule oni|H f
track Tunnels|swarm tank|S
 Kobold|small-humanoid|3|dig; traps; sense gold|
 Kobold Trapper|small-humanoid|3|traps; mines; tunnels|
 Kobold Chief|humanoid|4.5|mines; traps; tribe|
 Kobold Dragon-Priest|small-humanoid|3.5|fire prayers; dragon talk; heal|
track Hex|caster|
 Goblin Shaman|small-humanoid|3|curses; heal; totems|
 Goblin Sage|humanoid|6|great curses; foresight; potions|H f
 Hex Witch|humanoid|6|hexes; familiars; brew|H f
track Infernal|caster brute|S
 Imp|small-humanoid|2|small fire; fly; mischief|
 Lesser Demon|winged-humanoid|5|fire; fly; contracts|
 Hellhound Rider|humanoid|6|ride a hellhound; fire lance; charge|
 Archdemon|winged-humanoid|8|hellfire; command demons; contracts|H x
 Demon Lord|winged-humanoid|9|hellfire; armies of demons; contracts|H x !take a throne
track Knife|stealth swift|
 Goblin Assassin|small-humanoid|3.5|poison blades; vanish; climb|
 Shadow Oni|humanoid|7.5|horns; shadow step; blades|H f
"""
FAMILIES['beasts'] = """
depth 16
links Pack>Kin, Kin>Pack, Tails>Shrine, Shrine>Tails, Horn>Moonhop, Moonhop>Horn, Wing>Night, Night>Wing, Plague>Ratkin, Ratkin>Plague
track Pack|swarm swift|S
 Wolf Pup|small-beast|1.5|bite; smell; pack|
 Dire Wolf|beast|5|pack; howl; fast|
 Thunder Wolf|beast|7|lightning run; howl; bite|
 Fenrir|beast|14|devour; frost howl; storm run|
 Moon Wolf|beast|20|moon magic; storm run; pack of spirits|
names Wolf Pup, Young Wolf, Grey Wolf, Hunting Wolf, Pack Wolf, Dire Wolf, Howler, Alpha Wolf, Thunder Wolf, Storm Fang, Gale Runner, Sky Howler, Fenrir Whelp, Fenrir, Moon Devourer, Moon Wolf
track Kin|human swift|
 Shadow Wolf|beast|5|shadow step; howl; ambush|
 Wolfkin|humanoid|6|ears and tail; smell; pack|H a !befriend a human
 Beast King|humanoid|7|rule beasts; roar; transform|H f
names Shadow Pup, Shadow Wolf, Dusk Stalker, Night Fang, Wolf-Blooded^, Wolfkin^, Wolfkin Hunter^, Wolfkin Ranger^, Moon-Sworn^, Pack Chieftain^, Wolf Warlord^, Lycan Knight^, Moonlight Lord^, Beast Lord^, Beast King^
track Tails|caster stealth|S
 Fox Kit|small-beast|1.5|illusions; fox fire; quick|
 Kitsune|beast|4|illusions; fox fire; gains tails|
 Moon Fox|beast|5|moonlight magic; illusions; tails|
 Nine-Tails|humanoid|5.5|nine tails; illusions; fox fire|H h
 Celestial Fox|beast|10|star fire; ten tails; foresight| !grow ten tails
names Fox Kit, Fox Cub, Red Fox, Two-Tail, Fox Fire Kit, Three-Tail, Kitsune, Four-Tail, Moon Fox, Five-Tail, Six-Tail, Seven-Tail, Eight-Tail, Nine-Tails^, Nine-Tails Sage^, Celestial Fox
track Shrine|caster human|
 Spirit Fox|spirit|4|fox fire; float; bless|
 Fox Priestess|humanoid|5.5|shrine magic; blessings; fox fire|H a
 Fox of the Heavens|spirit|12|sun fire; blessings; foresight|
names Shrine Kit, Shrine Fox, Ember Fox, Lantern Fox, Bell Fox, Spirit Fox, Fox Priestess^, Shrine Keeper^, Oracle Fox^, Fox Sage^, Dream Fox, Comet Fox, Sun Fox, Dawn Fox, Fox of the Heavens
track Horn|swift brute|S
 Horned Rabbit|small-beast|1.5|charge; jump; hide|
 Al-miraj|beast|3|horn charge; leap; luck|
 Horned Beast|beast|8|great horn; charge; trample|
 Behemoth|beast|30|earth-shaking charge; great horns; trample|
names Horned Rabbit, Spike Hare, Jackalope, Al-miraj, Snow Hare, Frost Hare, Ram Hare, Horned Charger, Horned Beast, Crag Horn, Thunder Horn, Behemoth Calf, Behemoth, Mountain Horn, Sky-Piercer, World Horn
track Moonhop|swift human|
 Moon Rabbit|beast|2|moon leap; luck; kicks|
 Bunnykin|humanoid|5.5|long ears; kicks; luck|H a !befriend a human
 Moon Sovereign|humanoid|6|moon magic; rule the hares; kicks|H a
names Moon Hare, Lucky Hare, Silver Hare, Moon Rabbit, Star Hopper, Bunnykin^, Bunnykin Scout^, Bunnykin Duelist^, Moon Dancer^, Lunar Knight^, Moon Sage^, Moon Oracle^, Lunar Lord^, Moon Sovereign^, Moon Empress^
track Wing|swift stealth|S
 Bat|small-beast|1|fly; echo sense; drink blood|
 Giant Bat|flyer|6|fly; echo sense; blood|
 Storm Bat|flyer|10|thunder shriek; fly; dive|
 Eclipse Wing|flyer|30|blot out the sun; shriek; fly|
names Bat, Cave Bat, Shriek Bat, Fang Bat, Echo Bat, Giant Bat, Dusk Wing, Storm Bat, Thunder Wing, Night Glider, Great Glider, Sky Shrieker, Bat Colossus, Cloud Eater, Eclipse Wing, Eclipse Lord
track Night|stealth human swarm|
 Night Bat Swarm|flyer|1|cloud of bats; blind; drain|
 Vampire Bat Lord|winged-humanoid|6|bat wings; blood; swarm of bats|H f
 Lord of the Night|winged-humanoid|6.5|blood magic; bat armies; night flight|H f
names Blood Bat, Vampire Bat, Night Bat Swarm, Blood Swarm, Crimson Wing, Bat Familiar, Batkin^, Night Courtier^, Blood Baron^, Vampire Bat Lord^, Night Count^, Crimson Duke^, Night Prince^, Blood Monarch^, Lord of the Night^
track Plague|swarm stealth|S
 Rat|small-beast|1|swarm; plague bite; gnaw|
 Rat King|beast|3|command rats; plague; gnaw|
 Plague Rat Swarm|beast|1|a thousand rats; plague; climb|
 Plague Colossus|beast|20|plague cloud; crush; a body of rats|
names Rat, Sewer Rat, Plague Rat, Giant Rat, Rat Pack, Rat King, Swarm Mother, Plague Rat Swarm, Blight Rat, Rot Rat, Pestilence Rat, Gnawer of Walls, Ruin Rat, Plague Colossus, Famine Rat, The Thousand Mouths
track Ratkin|human stealth caster|
 Ratling|small-humanoid|3|steal; climb; poison darts|
 Ratkin Lord|humanoid|5.5|plague magic; rat armies; tunnels|H f
 Rat Emperor|humanoid|6|rule the undercity; plague magic; rat armies|H f
names Rat Scout, Ratling, Ratkin^, Ratkin Thief^, Ratkin Alchemist^, Ratkin Plaguebearer^, Ratkin Warlock^, Ratkin Chief^, Ratkin Lord^, Undercity Boss^, Undercity Sage^, Plague Prophet^, Plague Saint^, Rat Emperor^, King Under the Streets^
"""
FAMILIES['reptiles'] = """
depth 20
links Scale>Flame Tide, Wyrm>Dragonblood Flame, Dragonblood>Wyrm, Serpent>Coil, Coil>Serpent, Flame>Wyrm Scale, Tide>Wyrm Scale
track Scale|tank stealth|S
 Lizard|reptile|2|climb; tail drop; scales|
 Gecko Climber|reptile|3|stick to walls; camouflage; quick|
 Armored Drake|reptile|12|plate scales; charge; tail club|
 Lizardman Chief|humanoid|7|spear; swim; tribe|H f
track Wyrm|brute caster|S
 Wyrmling|reptile|2|tiny breath; scales; hoard sense|
 Drake|reptile|10|breath; scales; charge|
 Wyvern|dragon|25|flight; poison tail; breath|
 Dragon|dragon|60|great breath; flight; dragon magic|
 Elder Dragon|dragon|120|ancient magic; breath that melts stone; rule the sky| !live 1000 years
track Dragonblood|human brute|
 Frill Lizard|reptile|4|scare frill; spit; run|
 Dragonkin|winged-humanoid|6.5|wings and horns; breath; scales|H f !take a human form
 Dragon Sovereign|winged-humanoid|7|dragon magic; command dragons; breath|H f !defeat an elder dragon
track Serpent|stealth swift|S
 Snake|serpent|3|venom; coil; heat sight|
 Viper Lord|serpent|20|great venom; coil; hypnosis|
 Hydra|serpent|40|many heads; regrow; venom|
 World Serpent|serpent|500|circle the land; venom seas; shed the world| !swallow a hydra
track Coil|human caster|
 Lamia|half-serpent|12|coil; charm; venom|H f
 Naga|half-serpent|15|water magic; coil; venom|H f
 Gorgon|half-serpent|8|stone gaze; snake hair; venom|H x
track Flame|caster tank|S
 Salamander|reptile|2|fire skin; swim; regrow|
 Fire Salamander|reptile|6|fire; lava swim; regrow|
 Basilisk|reptile|12|stone gaze; venom; scales|
 Magma Drake|reptile|18|lava breath; magma skin; dig|
track Tide|swift brute|
 Sea Drake|reptile|12|swim; water breath; scales|
 Storm Drake|dragon|30|thunder breath; flight; storms|
"""
FAMILIES['plants'] = """
depth 14
links Wood>Grove Maw, Bloom>Grove Spore, Spore>Bloom Maw, Thorn>Maw Wood, Grove>Wood Bloom, Maw>Thorn Spore
track Wood|tank caster|S
 Sapling|plant|2|root; photosynthesis; bark skin|
 Treant|plant|15|great strength; roots; forest talk|
 Elder Treant|plant|40|forest command; earthquake roots; ancient|
track Bloom|caster stealth|S
 Mandrake|plant|1|scream; potion root; hide in soil|
 Bloom Spirit|plant|3|healing pollen; float; charm|
 Alraune|flower-humanoid|6|charm scent; vines; poison pollen|H f
 World Flower|plant|20|bloom magic; heal a land; charm| !heal a dying forest
track Spore|swarm caster|S
 Mushroom Folk|plant|2|spores; sleep cloud; grow back|
 Glowcap Colony|plant|1|many glowing mushrooms; spores; light|
 Fungal Lord|plant|8|spore army; mind spores; rot|
 Mycelium Mind|plant|30|a mind under the forest; spores; control|
track Thorn|brute stealth|S
 Thorn Vine|plant|3|thorns; grab; climb|
 Briar Beast|plant|6|thorn armor; charge; grab|
 Strangler Fig|plant|12|wrap; crush; climb towers|
 Thorn Knight|humanoid|7|thorn armor; vine whip; regrow|H f
track Grove|human caster|
 Dryad|humanoid|5.5|nature magic; tree step; heal|H a
 Forest Queen|humanoid|6|command the forest; nature magic; heal|H a !tend a sacred tree
track Maw|brute tank|
 Venus Trap|plant|8|snap jaws; lure; digest|
 Cactus Guard|plant|6|spines; water store; stand firm|
 Rotwood Horror|plant|14|rot; roots; drain|
"""
FAMILIES['constructs'] = """
depth 15
links Hoard>Strings, Steel>Golem Blade, Golem>Steel Gears, Strings>Hoard Gears, Gears>Golem Strings, Blade>Steel
track Hoard|stealth brute|S
 Mimic|construct|2|disguise as a chest; ambush; eat loot|
 Greater Mimic|construct|6|disguise as anything; swallow; loot magic|
 Door Mimic|construct|7|be a door; swallow; trap a room|
 Treasure Lord|humanoid|6|wear its hoard; gold magic; disguise|H h !eat 1000 items
 Dungeon Heart|construct|20|be a whole dungeon; traps; spawn monsters| !eat a dungeon core
track Steel|tank brute|S
 Living Armor|construct|6|armor body; no breath; parry|
 Dullahan|humanoid|7|headless; death steed; cursed blade|f
 Black Knight Shell|construct|8|cursed plate; charge; unbreakable|
track Golem|tank|S
 Clay Golem|construct|6|reshape; heavy; mend with clay|
 Stone Golem|construct|10|stone body; smash; endure|
 Iron Golem|construct|12|iron body; smash; immune to magic|
 Rune Golem|construct|14|rune beams; shield; repair|
 Mithril Colossus|construct|40|unbreakable; smash; shield allies|
track Strings|stealth caster|S
 Doll|construct|2|strings; tiny; mimic voices|
 Puppet|construct|3|strings; mimic people; hide|
 Arcane Doll|construct|3|spell strings; float; curse|
 Puppet Master|humanoid|6|command puppets; strings; mimic people|H h
track Gears|human swift swarm|
 Clockwork Spider|construct|3|gears; climb; repair|
 Automaton|humanoid|5.5|clockwork; tools in its arms; never tires|H a !find a heart
 Machine God|humanoid|7|command machines; forge; clockwork magic|H f !build a city of machines
track Blade|swift brute swarm|
 Animated Sword|construct|4|fly; cut; dance|
 Sword Legion|construct|1|a hundred flying blades; cut; guard|
"""
FAMILIES['elementals'] = """
depth 16
links Fire>Earth Air, Water>Ice Air, Earth>Fire Ice, Air>Water Fire, Ice>Water Earth
track Fire|caster brute|S
 Ember|elemental|1|fire body; fire bolt; merge with fire|
 Fire Elemental|elemental|8|fire storm; reform; burn|
 Magma Spirit|elemental|7|lava; melt; burn|
 Ifrit|humanoid|7|fire mastery; grant wishes; fire armor|H f
 Volcano Heart|elemental|50|eruption; lava rivers; rebirth|
track Water|caster swift|S
 Droplet|elemental|1|water body; water bolt; merge with water|
 Water Elemental|elemental|8|tidal wave; reform; drown|
 Steam Spirit|elemental|6|scald; fog; vanish|
 Undine|humanoid|6|water mastery; heal; drown|H h
track Earth|tank brute|S
 Pebble|elemental|1|stone body; rock throw; merge with stone|
 Earth Elemental|elemental|8|quake; stone armor; reform|
 Crystal Spirit|elemental|6|refract; shards; shield|
 Titan|giant|30|earth mastery; quake; stone body|
 Primal Avatar|giant|60|all four elements; reshape land; storms| !master all four elements
track Air|swift caster|S
 Gust|elemental|1|wind body; wind blade; merge with wind|
 Wind Elemental|elemental|8|tornado; reform; fly|
 Thunder Spirit|elemental|6|lightning; speed; shock|
 Sylph|humanoid|5.5|wind mastery; fly; blades of air|H h
 Storm Lord|elemental|20|storms; lightning; fly|
track Ice|tank caster human|
 Ice Spirit|elemental|6|freeze; ice armor; slow|
 Glacier Queen|humanoid|7|ice mastery; blizzard; frozen armies|H f
"""
FAMILIES['sea'] = """
depth 18
links Swamp>Song Reef, Shell>Reef, Current>Drift, Drift>Current Song, Song>Swamp Drift, Reef>Shell Swamp
track Swamp|swift swarm|S
 Tadpole|aquatic|1|swim; grow fast; slime skin|
 Giant Frog|beast|5|swallow; leap; poison skin|
 Frogman|humanoid|5|leap; tongue; swim|f
 Frog Sage|humanoid|5|water magic; tongue; heal|H f
track Shell|tank brute|S
 Crab|crawler|1|pincers; shell; sideways dash|
 Hermit Crab|crawler|4|any shell; hide; pinch|
 Giant Crab|crawler|10|crush; shell; bubble shield|
 Crab Knight|humanoid|7|shell armor; claw blade; swim|H f
 Fortress Crab|crawler|80|carry a castle; crush ships; shell| !carry a town on your back
track Current|swift caster|S
 Eel|serpent|3|shock; swim; slip free|
 Storm Eel|serpent|10|chain lightning; swim; coil|
 Sea Serpent|serpent|40|storm; coil ships; shock|
 Leviathan|serpent|300|tidal wave; swallow; sea lord|
track Drift|caster stealth|S
 Jellyfish|aquatic|1|sting; glow; float|
 Man o' War|aquatic|8|long stingers; drift; paralyze|
 Kraken Spawn|aquatic|12|tentacles; ink; pull under|
 Kraken|aquatic|100|sink ships; tentacles; deep call|
 Abyss Lord|aquatic|30|deep magic; darkness; command the sea| !reach the bottom of the sea
track Song|human caster|
 Mermaid|half-fish|6|song; water magic; legs on land|H h
 Siren|half-fish|6|deadly song; storms; charm|H h
 Sea Queen|half-fish|6.5|command the sea; song; storms|H f
track Reef|swarm stealth|
 Reef Swarm|aquatic|1|a school of biters; swarm; hide in reefs|
 Coral Guardian|aquatic|12|living reef; heal the sea; armor|
"""
FAMILIES['insects'] = """
depth 14
links Silk>Dust, Dust>Silk Swarm, Horn>Blade, Hive>Swarm Blade, Swarm>Hive Dust, Blade>Horn Hive
track Silk|tank caster|S
 Larva|insect|1|eat leaves; silk; cocoon|
 Silk Worm|insect|4|silk armor; bind; cocoon|
 Emperor Moth|winged-humanoid|6|dream dust; moonlight; flight|H f !fly to the moon tower
track Dust|caster stealth|S
 Moth|insect|1|fly; dust scales; night sight|
 Giant Moth|flyer|8|sleep dust; fly; light lure|
 Mothkin|winged-humanoid|5.5|moth wings; dust magic; antennae|H f
track Horn|tank brute|S
 Beetle|insect|1|hard shell; push; dig|
 Rhino Beetle|insect|6|horn charge; shell; lift|
 Stag Beetle|insect|6|pincer horns; shell; wrestle|
 Beetle Knight|humanoid|7|shell armor; horn lance; lift|H f
 Titan Beetle|insect|30|shell like a fortress; charge; carry towns|
track Hive|swarm swift|S
 Bee|insect|1|sting; fly; hive call|
 Hornet|flyer|4|stinger; swarm; fly|
 Hive Queen|winged-humanoid|6|command the hive; royal jelly; sting|H f
track Swarm|swarm caster|
 Firefly Swarm|insect|1|blinding lights; fly; swarm|
 Locust Swarm|insect|1|strip a field; swarm; fly|
 Plague Locust King|insect|10|command locusts; famine; fly|
track Blade|swift brute human|
 Dragonfly|flyer|4|fast flight; snatch; keen eyes|
 Dragonfly Knight|humanoid|6|wings; spear; fast flight|H f
 Mantis Duelist|humanoid|6.5|scythe arms; parry; strike first|H f
"""
FAMILIES['oddities'] = """
depth 12
links Gaze>Dream Page, Page>Gaze Dream, Dark>Glass, Glass>Dark Dream, Dream>Gaze Page
track Gaze|caster|S
 Floating Eyeball|oddity|1|gaze; float; see far|
 Evil Eye|oddity|4|curse gaze; float; many eyes|
 Gazer Lord|oddity|8|ten eye beams; anti-magic gaze; float|
 All-Seeing Eye|oddity|8|see everything; foresight; beams| !see every corner of the world
track Page|caster stealth|S
 Living Book|oddity|1|spells; paper cuts; read minds|
 Grimoire|oddity|2|many spells; summon; bind|
 Archive Lord|humanoid|6|all known spells; paper wings; bind|H h
 The Unwritten|oddity|6|rewrite what is; erase; ink magic| !finish the last book
track Dark|stealth|S
 Shadow|oddity|5|hide; stretch; steal shadows|
 Ink Stalker|oddity|5|ink body; write curses; slip through cracks|
 Shadow Sovereign|humanoid|6|shadow army; shadow step; eclipse|H h
track Glass|stealth caster human|S
 Mirror Shard|oddity|1|reflect; copy faces; cut|
 Living Painting|oddity|4|pull foes into its frame; change scenes; hide|
 Mirror Twin|humanoid|6|copy anyone; reflect spells; trade places|H h
track Dream|caster tank swarm|
 Puzzle Box|oddity|2|riddles; trap inside; unfold|
 Scroll Swarm|oddity|1|a flock of spells; paper storm; swarm|
 Dream Eater|oddity|7|eat dreams; sleep spell; float|
 Nightmare Eye|oddity|10|dream gaze; madness; float|
"""
FAMILIES['monster-folk'] = """
depth 12
links Orc>Bloodrite Giantkin, Bloodrite>Orc Underdark, Lizard>Sky, Sky>Lizard, Underdark>Bloodrite, Giantkin>Orc
track Orc|brute tank|S
 Orc Whelp|small-humanoid|3.5|strength; rage; tough|f
 Orc Warrior|humanoid|6.5|great axe; rage; war cry|H f
 Orc Warlord|humanoid|7|warband; rage; great axe|H f
 Orc King|humanoid|7.5|rule the orc nation; rage; war|H f !unite the clans
track Bloodrite|caster|
 Orc Shaman|humanoid|6|blood magic; totems; heal|H f
 Matriarch of the Dark|humanoid|6|dark magic; rule the underdark; spiders|H f
track Lizard|tank swift|S
 Lizardman Hatchling|small-humanoid|3.5|swim; scales; spear|f
 Lizardman Warrior|humanoid|6.5|spear; shield; swim|H f
 Dragonewt|humanoid|6.5|scales; small wings; breath|H f
track Sky|swift caster|S
 Harpy Chick|small-humanoid|3.5|fly; talons; song|f
 Harpy|winged-humanoid|5.5|feathered arms; dive; song|H f
 Harpy Queen|winged-humanoid|5.5|feathered arms; song; dive|H f
 Storm Harpy|winged-humanoid|6|thunder wings; storms; dive|H f
track Underdark|caster stealth|S
 Dark Elf Changeling|small-humanoid|3.5|magic; night sight; stealth|f
 Dark Elf|humanoid|5.5|dark magic; stealth; long life|H a
 Dark Elf Blademaster|humanoid|6|twin blades; shadow step; poison|H a
track Giantkin|brute tank|
 Ogre|humanoid|10|club; strength; eat anything|f
 Troll|humanoid|11|regrow; strength; stone at sunrise|f
 Giant|giant|25|boulders; strength; stomp|f
"""

def slug(n):
    return re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')

def parse(text):
    depth, tracks, links = 0, [], {}
    for line in text.strip().splitlines():
        if line.startswith('depth'):
            depth = int(line.split()[1])
        elif line.startswith('links '):
            for part in line[6:].split(','):
                a, b = part.split('>')
                links.setdefault(a.strip(), []).extend(b.split())
        elif line.startswith('names '):
            tracks[-1]['names'] = [n.strip() for n in line[6:].split(',')]
        elif line.startswith('track '):
            name, roles, flags = (line[6:].split('|') + [''])[:3]
            tracks.append(dict(name=name, roles=roles.split(), start='S' in flags, rungs=[]))
        elif line.strip():
            name, body, size, skills, flags = (line.strip().split('|') + [''])[:5]
            need = flags.split('!', 1)[1].strip() if '!' in flags else ''
            fl = flags.split('!', 1)[0].split()
            towns = {'a': 'accepted', 'h': 'hidden', 'f': 'feared', 'x': 'hunted'}
            tracks[-1]['rungs'].append(dict(name=name, body=body, size=float(size), skills=[s.strip() for s in skills.split(';')],
                                            human='H' in fl, towns=next((towns[c] for c in fl if c in towns), 'hunted'), needs=need))
    return depth, tracks, links

LINKS = {}
forms, grid = [], {}  # grid[(family, track index, stage)] = form
for fam, text in FAMILIES.items():
    depth, tracks, links = parse(text)
    tid = {t['name']: i for i, t in enumerate(tracks)}
    LINKS[fam] = links
    for ti, tr in enumerate(tracks):
        rungs = tr['rungs']
        first = 1 if tr['start'] else 2          # tracks you can't start on begin at stage 2
        span = depth - first + 1
        for k in range(span):
            stage = first + k
            # which rung this stage grows from, and how far up its tier ladder it is
            pos = k * len(rungs) / span
            ri = min(len(rungs) - 1, int(pos))
            r = rungs[ri]
            start_k = next(j for j in range(span) if min(len(rungs) - 1, int(j * len(rungs) / span)) == ri)
            tier = k - start_k
            name = (TIERS[min(tier, len(TIERS) - 1)] + ' ' + r['name']).strip() if tier else r['name']
            human = r['human']
            if tr.get('names'):
                assert len(tr['names']) == span, '%s %s: %d names for %d stages' % (fam, tr['name'], len(tr['names']), span)
                name = tr['names'][k]
                human = name.endswith('^')
                name = name.rstrip('^')
            if tier >= len(TIERS) and not tr.get('names'):
                name = '%s %s %s' % (TIERS[-1], r['name'], 'I' * (tier - len(TIERS) + 2))
            nxt = rungs[ri + 1] if ri + 1 < len(rungs) else r
            # size grows from this rung's toward the next one's
            frac = pos - ri
            size = round(r['size'] * (nxt['size'] / r['size']) ** min(frac, 1.0) * (1.0 + 0.04 * tier), 1)
            boost = ['', 'stronger ' + r['skills'][0], 'mastery of ' + r['skills'][1], 'an aura of ' + r['skills'][2],
                     'a legend\'s ' + r['skills'][0], 'a myth\'s ' + r['skills'][1], 'the first ' + r['skills'][2]][min(tier, 6)]
            f = dict(id=slug('%s %s' % (name, fam)) if any(slug(name) == g['id'].rsplit('-' + fam, 1)[0] for g in forms) else slug(name),
                     name=name, family=fam, track=tr['name'], stage=stage, start=tr['start'] and stage == 1,
                     human_form=human, body=(r['body'] if (not human or 'human' in r['body'] or r['body'].startswith('half')) else 'humanoid'), size_ft=size, roles=tr['roles'],
                     skills=r['skills'] + ([boost] if boost else []), towns=r['towns'],
                     needs=r['needs'] if (tier == 0 and r['needs']) else '', evolves_to=[])
            forms.append(f)
            grid[(fam, ti, stage)] = f
    # wiring: keep to your track, and cross to one or two other tracks of the family that share a role (the ones
    # closest in the list first), so every evolution is a choice of 2 or 3
    for ti, tr in enumerate(tracks):
        for stage in range(1, depth):
            f = grid.get((fam, ti, stage))
            if not f:
                continue
            opts = []
            if (fam, ti, stage + 1) in grid:
                opts.append(grid[(fam, ti, stage + 1)])
            allowed = [tid[n] for n in links.get(tr['name'], [])]
            assert allowed, '%s %s crosses nowhere' % (fam, tr['name'])
            others = [tj for tj in allowed if (fam, tj, stage + 1) in grid]
            # vary which neighbours are offered by stage, so the same track crosses to different tracks as it grows
            if others:
                shift = stage % len(others)
                others = others[shift:] + others[:shift]
            want = 3 if stage % 2 else 2
            for tj in others:
                if len(opts) >= want:
                    break
                opts.append(grid[(fam, tj, stage + 1)])
            f['evolves_to'] = [dict(to=g['id'], level=level_of(g['stage']), needs=g['needs']) for g in opts]

# every form can be reached: one nobody evolves into is offered by the form of the stage before that shares the most
# roles (as its third choice, or in place of its last crossing when it already has three)
for f in forms:
    if f['start'] or any(e['to'] == f['id'] for g in forms for e in g['evolves_to']):
        continue
    prev = [g for g in forms if g['family'] == f['family'] and g['stage'] == f['stage'] - 1
            and (g['track'] == f['track'] or f['track'] in LINKS[f['family']].get(g['track'], []))]
    for g in prev[:2]:
        e = dict(to=f['id'], level=level_of(f['stage']), needs=f['needs'])
        if len(g['evolves_to']) < 3:
            g['evolves_to'].append(e)
        else:
            g['evolves_to'][-1] = e

ids = [f['id'] for f in forms]
dupes = sorted({i for i in ids if ids.count(i) > 1})
assert not dupes, dupes[:10]
idx = {f['id']: f for f in forms}
# a deed on a form only applies to the first stage of its rung; the rest of that rung needs nothing more
for f in forms:
    f.pop('needs')
    f['weak_to'] = ''

out = {'about': 'Neverdeep: every monster you can start as (start: true) or evolve into. Each family is 12 to 20 stages deep '
                '(a new stage opens every 5 levels); every evolution is a choice of 2 or 3: keep to your lineage (track) or cross '
                'to another that shares a role; some need a deed. On every evolution the player also picks an Aspect. Sizes in feet. '
                'towns: accepted, hidden (passes if disguised), feared, hunted.',
       'families': list(FAMILIES), 'aspects': {k: {'gives': v[0], 'weak_to': v[1]} for k, v in ASPECTS.items()}, 'forms': forms}
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
from functools import lru_cache
@lru_cache(None)
def paths(i):
    f = idx[i]
    return 1 if not f['evolves_to'] else sum(paths(e['to']) for e in f['evolves_to'])
starts = [f for f in forms if f['start']]
print(len(forms), 'forms,', len(starts), 'starts, about %.1e paths start to end (before Aspects)' % sum(paths(s['id']) for s in starts))
