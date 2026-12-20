"""Writes Neverdeep's monster list (data/monsters.json): every form you can start as or evolve into.

Each family is a wide tree, so no two runs feel the same:
  - five stages (levels 10, 25, 45 and 70 open the next one), and every form can go several ways;
  - each form has roles (brute, swift, caster, tank, swarm, stealth, human); an evolution can go to any next-stage form
    of its family that shares a role, so a start has dozens of paths to its ends;
  - some forms also need a deed (`needs`), and a few cross into another family's tree;
  - on top of every evolution the player picks an Aspect (fire, frost, storm, venom, shadow, holy, blood, arcane,
    nature), which changes its look, skills and weakness: forms × aspects.
Rows: "Name|body|size ft|skill; skill; skill|roles|flags" where flags are H (human-like: the creator styles it),
towns a/h/f/x (accepted, hidden, feared, hunted; default x), S (a start) and !deed. Sizes in feet."""
import json, re, sys

LEVELS = {2: 10, 3: 25, 4: 45, 5: 70}
ASPECTS = {
    'fire': ('flame skin, burns what it hits', 'frost'), 'frost': ('ice armor, slows what it hits', 'fire'),
    'storm': ('lightning speed, chain shocks', 'earth'), 'venom': ('poison in every attack', 'holy'),
    'shadow': ('stealth, strikes from darkness', 'holy'), 'holy': ('light, heals itself, hurts undead', 'shadow'),
    'blood': ('drains life, grows with kills', 'holy'), 'arcane': ('spell power, mana shields', 'iron'),
    'nature': ('regrowth, poison resistance, plant allies', 'fire'),
}

FAMILIES = {
 'ooze': """
Slime|blob|1|absorb; squeeze through gaps; split|swift caster|S
Acid Slime|blob|1|absorb; acid touch; melt armor|brute|S
Metal Slime|blob|1|absorb; hard shell; flee fast|tank swift|S
Shadow Ooze|blob|1|absorb; hide in shadow; drain|stealth|S
Great Slime|blob|4|engulf; absorb; bounce|brute tank
Sticky Slime|blob|3|web glue; trap; climb walls|stealth swarm
Mimic Slime|blob|2|copy a shape; disguise; absorb|stealth human
Bubble Slime|blob|2|float; burst; carry others|swift caster
Swarm Slime|blob|1|split into many; rejoin; overwhelm|swarm
Iron Jelly|blob|5|steel skin; reflect blows; heavy|tank
King Slime|blob|9|crown; command slimes; crush|swarm brute
Devouring Slime|blob|8|devour; copy a skill; grow|brute caster
Phantom Gel|blob|5|turn invisible; pass under doors; poison|stealth swift
Prism Slime|blob|4|refract light; beams; split colors|caster
Slime Knight|humanoid|6|jelly armor; reform; sword of goo|human tank|H f
Slime Maiden|humanoid|5.5|shape-shift; charm; copy a skill|human stealth|H h
Ooze Colossus|blob|25|engulf a house; tidal body; regrow|brute tank
Hive Ooze|blob|10|bud children; share their eyes; swarm|swarm caster
Void Slime|blob|8|swallow magic; drain mana; phase|caster stealth
Slime Lord|humanoid|6|shape-shift; copy any skill; absorb|human caster swarm|H h
Demon Slime|blob|15|devour; demon magic; copy any skill|brute caster
Primordial Ooze|blob|60|first life; make slimes; unkillable|swarm tank brute|!absorb 100 kinds of monster
Slime Sovereign|humanoid|6.5|any shape; rule slimes; copy any skill|human swarm stealth|H h!rule a slime kingdom
""",
 'crawlers': """
Spider|crawler|1|webs; poison bite; climb walls|stealth swift|S
Scorpion|crawler|1|stinger; burrow; hard plates|tank brute|S
Centipede|serpent|2|many legs; paralyze bite; coil|swift brute|S
Ant|crawler|1|carry ten times its weight; call the colony; acid spray|swarm tank|S
Weaver Spider|crawler|4|threads that cut; webs; poison|stealth caster
Jumping Spider|crawler|2|leap; pounce; keen eyes|swift
Trapdoor Spider|crawler|3|burrow; ambush; snap|stealth brute
Sand Stalker|crawler|5|burrow; sand cloak; stinger|stealth tank
Armored Scorpion|crawler|6|plates; crush claws; stinger|tank brute
Giant Centipede|serpent|14|coil; paralyze; tunnel|brute swift
Ant Soldier|crawler|4|mandibles; acid; dig|swarm tank
Ant Worker Swarm|crawler|1|build; swarm; carry|swarm
Widow Matriarch|crawler|8|brood; venom; webs|swarm caster
Phase Spider|crawler|5|blink; webs between worlds; poison|stealth caster swift
Deathstalker|crawler|8|stinger; burrow; death venom|brute stealth
Bone Centipede|serpent|18|bone armor; coil; tunnel|tank brute
Ant General|crawler|7|command; acid; war cry|swarm brute
Arachne|half-spider|8|webs; poison; thread magic|human caster stealth|H f
Scorpion Knight|half-scorpion|8|stinger lance; plate armor; burrow|human tank brute|H f
Ant Queen|humanoid|6|command the colony; build; acid|human swarm|H f
Mantis Blade|crawler|7|scythe arms; lightning cuts; hide|swift brute
Spider Queen|crawler|20|brood; webs; mind threads|swarm caster stealth|!lead a nest
Silk Empress|half-spider|9|thread magic; puppet foes; webs|human caster|H f
Earth Wyrm Centipede|serpent|60|swallow; tunnel mountains; poison|brute tank
Hive Sovereign|humanoid|7|one mind with the colony; build cities; acid|human swarm|H f!found a colony of 1000
""",
 'undead': """
Skeleton|skeleton|6|wear any armor; rebuild from bones; no breath|tank brute|S
Zombie|humanoid|6|hard to kill; infecting bite; strength|brute swarm|S
Ghoul|humanoid|5.5|eat to heal; paralyze claws; see in the dark|swift brute|S
Bone Rat|small-beast|1|tiny; gnaw; swarm|swarm stealth|S
Vampire Spawn|humanoid|5.5|drink blood; mist step; charm|stealth human|S H h
Skeleton Archer|skeleton|6|bone arrows; keen aim; no breath|swift
Skeleton Mage|skeleton|6|dark bolt; bone shield; raise bones|caster
Plague Zombie|humanoid|6|plague cloud; burst; infect|swarm brute
Ghoul Stalker|humanoid|5.5|stalk; leap; paralyze|stealth swift
Bone Hound|beast|4|bone fangs; pack; track|swift swarm
Vampire|humanoid|6|blood magic; bats; charm|human stealth caster|H h
Skeleton Knight|skeleton|6.5|armor; death charge; raise bones|tank brute
Lich|skeleton|6.5|dark magic; phylactery; raise the dead|caster
Ghoul Lord|humanoid|7|devour; pack of ghouls; rot|swarm brute
Flesh Golem|humanoid|10|stitched strength; slam; unfeeling|brute tank
Bone Dragon Hatchling|dragon|12|bone breath; flight; fear|brute caster
Banshee Knight|skeleton|6.5|death wail; ghost steed; lance|swift caster
Vampire Countess|humanoid|6|blood magic; charm; mist|human caster stealth|H h
Death Knight|skeleton|7.5|death blade; undead steed; fear|tank brute
Elder Lich|skeleton|7|the highest magic; aura of death; command undead|caster swarm|H h
Plague Lord|humanoid|8|plague; command zombies; rot|swarm caster
Bone Dragon|dragon|50|bone breath; flight; fear|brute tank
True Ancestor|humanoid|6|blood magic; walk in sunlight; command vampires|human caster|H h
Death Emperor|skeleton|8|rule the dead; death magic; time stop|caster swarm|H h!keep a kingdom of the dead
Dread Wyrm|dragon|90|death breath; shadow flight; raise armies|brute caster|!slay a living dragon
""",
 'spirits': """
Wisp|spirit|1|light; float; lure|caster swift|S
Ghost|spirit|5|pass through walls; possess; chill touch|stealth|S
Poltergeist|spirit|3|throw things; invisible; scare|caster brute|S
Lantern Spirit|spirit|2|bright light; guide; burn|caster
Wraith|spirit|7|drain life; shadow step; possess|stealth brute
Banshee|spirit|6|death wail; float; foresee death|caster
Shade|spirit|6|hide in shadow; drain; copy shapes|stealth
Will-o-Pack|spirit|1|many lights; lure; swarm|swarm swift
Phantom Knight|spirit|7|ghost blade; pass through; charge|brute tank
Spirit Fox|spirit|4|illusions; fox fire; float|swift caster
Specter|spirit|8|fear; possess; drain|stealth caster
Grave Warden|spirit|9|guard the dead; chains; heal|tank holy
Storm Spirit|spirit|7|lightning; fly; scream|caster swift
Haunt Lord|spirit|8|haunt a house; many ghosts; fear|swarm caster
Fallen Angel|winged-humanoid|6|black feathered wings; dark light; flight|human caster|H f
Angel|winged-humanoid|6|white feathered wings; holy light; flight|human caster tank|H a!save a town
Demon|winged-humanoid|7|horns and wings; hellfire; contracts|human brute|H x
Spirit Lord|humanoid|6|command spirits; possess; float|human swarm caster|H h
Nightmare|spirit|10|walk in dreams; fear; feed on terror|stealth caster
Seraph|winged-humanoid|7|six wings; judgment; holy fire|human caster|H a!be forgiven by a god
Demon King|winged-humanoid|8|hellfire; command demons; contracts|human brute swarm|H x
Ghost Emperor|spirit|12|command every ghost; possess an army; fear|swarm caster
""",
 'goblin-kin': """
Goblin|small-humanoid|3|tribe; traps; scavenge|swarm stealth|S
Kobold|small-humanoid|3|dig; traps; sense gold|swarm tank|S
Imp|small-humanoid|2|small fire; fly; mischief|caster swift|S
Goblin Rider|small-humanoid|3|ride a wolf; spear; raid|swift
Goblin Shaman|small-humanoid|3|curses; heal; totems|caster
Hobgoblin|humanoid|6|weapons; war cry; drill|brute tank
Kobold Trapper|small-humanoid|3|traps; mines; tunnels|stealth
Kobold Dragon-Priest|small-humanoid|3.5|fire prayers; dragon talk; heal|caster
Lesser Demon|winged-humanoid|5|fire; fly; contracts|caster brute
Goblin Assassin|small-humanoid|3.5|poison blades; vanish; climb|stealth swift
Bugbear|humanoid|7|ambush; great club; strength|brute stealth
Goblin Lord|humanoid|7|command; build a village; war|swarm brute
Kobold Chief|humanoid|4.5|mines; traps; tribe|swarm tank
Hobgoblin Warlord|humanoid|7.5|drill troops; siege; war cry|brute swarm
Goblin Sage|humanoid|6|great curses; foresight; potions|caster human|H f
Hellhound Rider|humanoid|6|ride a hellhound; fire lance; charge|swift brute
Oni|humanoid|7.5|horns; great strength; thunder|human brute|H f
Archdemon|winged-humanoid|8|hellfire; command demons; contracts|human caster swarm|H x
Goblin King|humanoid|7|rule goblin nations; diplomacy; war|human swarm|H f!unite three tribes
Shadow Oni|humanoid|7.5|horns; shadow step; blades|human stealth swift|H f
Oni Lord|humanoid|9|thunder; great strength; rule oni|human brute swarm|H f
Demon Lord|winged-humanoid|9|hellfire; armies of demons; contracts|human caster brute|H x!take a throne
""",
 'beasts': """
Wolf Pup|small-beast|1.5|bite; smell; pack|swarm swift|S
Fox Kit|small-beast|1.5|illusions; fox fire; quick|caster stealth|S
Horned Rabbit|small-beast|1.5|charge; jump; hide|swift brute|S
Bat|small-beast|1|fly; echo sense; drink blood|swift stealth|S
Rat|small-beast|1|swarm; plague bite; gnaw|swarm stealth|S
Dire Wolf|beast|5|pack; howl; fast|swarm brute
Shadow Wolf|beast|5|shadow step; howl; ambush|stealth swift
Kitsune|beast|4|illusions; fox fire; gains tails|caster
Al-miraj|beast|3|horn charge; leap; luck|brute swift
Giant Bat|flyer|6|fly; echo sense; blood|swift
Rat King|beast|3|command rats; plague; gnaw|swarm
Snow Hare|beast|3|blizzard dash; camouflage; kick|swift stealth
Thunder Wolf|beast|7|lightning run; howl; bite|swift brute
Moon Fox|beast|5|moonlight magic; illusions; tails|caster stealth
Plague Rat Swarm|beast|1|a thousand rats; plague; climb|swarm
Night Bat Swarm|flyer|1|cloud of bats; blind; drain|swarm stealth
Horned Beast|beast|8|great horn; charge; trample|brute tank
Fenrir|beast|14|devour; frost howl; storm run|brute swift
Nine-Tails|humanoid|5.5|nine tails; illusions; fox fire|human caster|H h
Wolfkin|humanoid|6|ears and tail; smell; pack|human swift swarm|H a!befriend a human
Vampire Bat Lord|winged-humanoid|6|bat wings; blood; swarm of bats|human swarm stealth|H f
Bunnykin|humanoid|5.5|long ears; kicks; luck|human swift|H a!befriend a human
Moon Wolf|beast|20|moon magic; storm run; pack of spirits|brute caster
Celestial Fox|beast|10|star fire; ten tails; foresight|caster|!grow ten tails
Beast King|humanoid|7|rule beasts; roar; transform|human brute swarm|H f
""",
 'reptiles': """
Lizard|reptile|2|climb; tail drop; scales|tank stealth|S
Wyrmling|reptile|2|tiny breath; scales; hoard sense|brute caster|S
Snake|serpent|3|venom; coil; heat sight|stealth swift|S
Salamander|reptile|2|fire skin; swim; regrow|caster tank|S
Drake|reptile|10|breath; scales; charge|brute tank
Gecko Climber|reptile|3|stick to walls; camouflage; quick|stealth swift
Frill Lizard|reptile|4|scare frill; spit; run|swift
Lamia|half-serpent|12|coil; charm; venom|human stealth|H f
Basilisk|reptile|12|stone gaze; venom; scales|caster tank
Fire Salamander|reptile|6|fire; lava swim; regrow|caster
Sea Drake|reptile|12|swim; water breath; scales|swift brute
Armored Drake|reptile|12|plate scales; charge; tail club|tank brute
Viper Lord|serpent|20|great venom; coil; hypnosis|stealth caster
Wyvern|dragon|25|flight; poison tail; breath|swift brute
Lizardman Chief|humanoid|7|spear; swim; tribe|human swarm tank|H f
Magma Drake|reptile|18|lava breath; magma skin; dig|brute caster
Naga|half-serpent|15|water magic; coil; venom|human caster|H f
Gorgon|half-serpent|8|stone gaze; snake hair; venom|human caster stealth|H x
Dragon|dragon|60|great breath; flight; dragon magic|brute caster tank
Dragonkin|winged-humanoid|6.5|wings and horns; breath; scales|human brute|H f!take a human form
Hydra|serpent|40|many heads; regrow; venom|brute tank
Elder Dragon|dragon|120|ancient magic; breath that melts stone; rule the sky|caster brute|!live 1000 years
Dragon Sovereign|winged-humanoid|7|dragon magic; command dragons; breath|human caster|H f!defeat an elder dragon
""",
 'plants': """
Sapling|plant|2|root; photosynthesis; bark skin|tank caster|S
Mandrake|plant|1|scream; potion root; hide in soil|caster stealth|S
Mushroom Folk|plant|2|spores; sleep cloud; grow back|swarm caster|S
Thorn Vine|plant|3|thorns; grab; climb|brute stealth|S
Treant|plant|15|great strength; roots; forest talk|tank brute
Briar Beast|plant|6|thorn armor; charge; grab|brute
Alraune|flower-humanoid|6|charm scent; vines; poison pollen|human caster|H f
Fungal Lord|plant|8|spore army; mind spores; rot|swarm caster
Bloom Spirit|plant|3|healing pollen; float; charm|caster
Cactus Guard|plant|6|spines; water store; stand firm|tank
Strangler Fig|plant|12|wrap; crush; climb towers|brute stealth
Glowcap Colony|plant|1|many glowing mushrooms; spores; light|swarm
Venus Trap|plant|8|snap jaws; lure; digest|brute stealth
Dryad|humanoid|5.5|nature magic; tree step; heal|human caster|H a
Rotwood Horror|plant|14|rot; roots; drain|brute tank
Mycelium Mind|plant|30|a mind under the forest; spores; control|swarm caster
World Flower|plant|20|bloom magic; heal a land; charm|caster|!heal a dying forest
Elder Treant|plant|40|forest command; earthquake roots; ancient|tank brute
Forest Queen|humanoid|6|command the forest; nature magic; heal|human caster swarm|H a!tend a sacred tree
Thorn Knight|humanoid|7|thorn armor; vine whip; regrow|human tank brute|H f
""",
 'constructs': """
Mimic|construct|2|disguise as a chest; ambush; eat loot|stealth brute|S
Living Armor|construct|6|armor body; no breath; parry|tank brute|S
Clay Golem|construct|6|reshape; heavy; mend with clay|tank|S
Doll|construct|2|strings; tiny; mimic voices|stealth caster|S
Greater Mimic|construct|6|disguise as anything; swallow; loot magic|stealth brute
Door Mimic|construct|7|be a door; swallow; trap a room|stealth tank
Animated Sword|construct|4|fly; cut; dance|swift brute
Dullahan|humanoid|7|headless; death steed; cursed blade|brute swift|f
Stone Golem|construct|10|stone body; smash; endure|tank brute
Puppet|construct|3|strings; mimic people; hide|stealth human
Clockwork Spider|construct|3|gears; climb; repair|swift swarm
Arcane Doll|construct|3|spell strings; float; curse|caster
Treasure Lord|humanoid|6|wear its hoard; gold magic; disguise|human caster|H h!eat 1000 items
Iron Golem|construct|12|iron body; smash; immune to magic|tank brute
Automaton|humanoid|5.5|clockwork; tools in its arms; never tires|human tank swift|H a!find a heart
Puppet Master|humanoid|6|command puppets; strings; mimic people|human swarm caster|H h
Sword Legion|construct|1|a hundred flying blades; cut; guard|swarm swift
Rune Golem|construct|14|rune beams; shield; repair|caster tank
Mithril Colossus|construct|40|unbreakable; smash; shield allies|tank brute
Dungeon Heart|construct|20|be a whole dungeon; traps; spawn monsters|swarm stealth caster|!eat a dungeon core
Machine God|humanoid|7|command machines; forge; clockwork magic|human caster swarm|H f!build a city of machines
""",
 'elementals': """
Ember|elemental|1|fire body; fire bolt; merge with fire|caster brute|S
Droplet|elemental|1|water body; water bolt; merge with water|caster swift|S
Pebble|elemental|1|stone body; rock throw; merge with stone|tank brute|S
Gust|elemental|1|wind body; wind blade; merge with wind|swift caster|S
Fire Elemental|elemental|8|fire storm; reform; burn|caster brute
Water Elemental|elemental|8|tidal wave; reform; drown|caster tank
Earth Elemental|elemental|8|quake; stone armor; reform|tank brute
Wind Elemental|elemental|8|tornado; reform; fly|swift caster
Magma Spirit|elemental|7|lava; melt; burn|brute
Ice Spirit|elemental|6|freeze; ice armor; slow|tank caster
Thunder Spirit|elemental|6|lightning; speed; shock|swift
Steam Spirit|elemental|6|scald; fog; vanish|stealth
Crystal Spirit|elemental|6|refract; shards; shield|caster tank
Ifrit|humanoid|7|fire mastery; grant wishes; fire armor|human caster brute|H f
Undine|humanoid|6|water mastery; heal; drown|human caster|H h
Titan|giant|30|earth mastery; quake; stone body|tank brute
Sylph|humanoid|5.5|wind mastery; fly; blades of air|human swift|H h
Storm Lord|elemental|20|storms; lightning; fly|caster swift
Glacier Queen|humanoid|7|ice mastery; blizzard; frozen armies|human caster|H f
Volcano Heart|elemental|50|eruption; lava rivers; rebirth|brute caster
Primal Avatar|giant|60|all four elements; reshape land; storms|caster brute|!master all four elements
""",
 'sea': """
Tadpole|aquatic|1|swim; grow fast; slime skin|swift swarm|S
Crab|crawler|1|pincers; shell; sideways dash|tank brute|S
Eel|serpent|3|shock; swim; slip free|swift caster|S
Jellyfish|aquatic|1|sting; glow; float|caster stealth|S
Frogman|humanoid|5|leap; tongue; swim|human swift|f
Giant Frog|beast|5|swallow; leap; poison skin|brute
Giant Crab|crawler|10|crush; shell; bubble shield|tank brute
Hermit Crab|crawler|4|any shell; hide; pinch|tank stealth
Storm Eel|serpent|10|chain lightning; swim; coil|caster swift
Sea Serpent|serpent|40|storm; coil ships; shock|brute swift
Kraken Spawn|aquatic|12|tentacles; ink; pull under|brute stealth
Man o' War|aquatic|8|long stingers; drift; paralyze|caster stealth
Reef Swarm|aquatic|1|a school of biters; swarm; hide in reefs|swarm
Mermaid|half-fish|6|song; water magic; legs on land|human caster|H h
Frog Sage|humanoid|5|water magic; tongue; heal|human caster|H f
Crab Knight|humanoid|7|shell armor; claw blade; swim|human tank|H f
Siren|half-fish|6|deadly song; storms; charm|human caster stealth|H h
Kraken|aquatic|100|sink ships; tentacles; deep call|brute
Leviathan|serpent|300|tidal wave; swallow; sea lord|brute tank
Abyss Lord|aquatic|30|deep magic; darkness; command the sea|caster swarm|!reach the bottom of the sea
Sea Queen|half-fish|6.5|command the sea; song; storms|human caster swarm|H f
""",
 'insects': """
Larva|insect|1|eat leaves; silk; cocoon|tank caster|S
Moth|insect|1|fly; dust scales; night sight|caster stealth|S
Beetle|insect|1|hard shell; push; dig|tank brute|S
Bee|insect|1|sting; fly; hive call|swarm swift|S
Giant Moth|flyer|8|sleep dust; fly; light lure|caster
Silk Worm|insect|4|silk armor; bind; cocoon|tank
Rhino Beetle|insect|6|horn charge; shell; lift|brute tank
Firefly Swarm|insect|1|blinding lights; fly; swarm|swarm caster
Hornet|flyer|4|stinger; swarm; fly|swift brute
Dragonfly|flyer|4|fast flight; snatch; keen eyes|swift
Stag Beetle|insect|6|pincer horns; shell; wrestle|brute
Locust Swarm|insect|1|strip a field; swarm; fly|swarm
Mothkin|winged-humanoid|5.5|moth wings; dust magic; antennae|human caster|H f
Beetle Knight|humanoid|7|shell armor; horn lance; lift|human tank brute|H f
Hive Queen|winged-humanoid|6|command the hive; royal jelly; sting|human swarm|H f
Dragonfly Knight|humanoid|6|wings; spear; fast flight|human swift|H f
Mantis Duelist|humanoid|6.5|scythe arms; parry; strike first|human swift brute|H f
Plague Locust King|insect|10|command locusts; famine; fly|swarm brute
Emperor Moth|winged-humanoid|6|dream dust; moonlight; flight|human caster|H f!fly to the moon tower
Titan Beetle|insect|30|shell like a fortress; charge; carry towns|tank brute
""",
 'oddities': """
Floating Eyeball|oddity|1|gaze; float; see far|caster|S
Living Book|oddity|1|spells; paper cuts; read minds|caster stealth|S
Shadow|oddity|5|hide; stretch; steal shadows|stealth|S
Mirror Shard|oddity|1|reflect; copy faces; cut|stealth caster|S
Evil Eye|oddity|4|curse gaze; float; many eyes|caster
Grimoire|oddity|2|many spells; summon; bind|caster
Watcher|oddity|3|see through walls; alarm; float|stealth caster
Scroll Swarm|oddity|1|a flock of spells; paper storm; swarm|swarm caster
Ink Stalker|oddity|5|ink body; write curses; slip through cracks|stealth caster
Living Painting|oddity|4|pull foes into its frame; change scenes; hide|stealth caster
Puzzle Box|oddity|2|riddles; trap inside; unfold|tank caster
Mirror Twin|humanoid|6|copy anyone; reflect spells; trade places|human stealth|H h
Dream Eater|oddity|7|eat dreams; sleep spell; float|caster stealth
Gazer Lord|oddity|8|ten eye beams; anti-magic gaze; float|caster tank
Archive Lord|humanoid|6|all known spells; paper wings; bind|human caster|H h
Shadow Sovereign|humanoid|6|shadow army; shadow step; eclipse|human stealth swarm|H h
Nightmare Eye|oddity|10|dream gaze; madness; float|caster stealth
All-Seeing Eye|oddity|8|see everything; foresight; beams|caster|!see every corner of the world
The Unwritten|oddity|6|rewrite what is; erase; ink magic|caster stealth|!finish the last book
""",
 'monster-folk': """
Orc Whelp|small-humanoid|3.5|strength; rage; tough|brute tank|S f
Lizardman Hatchling|small-humanoid|3.5|swim; scales; spear|tank swift|S f
Harpy Chick|small-humanoid|3.5|fly; talons; song|swift caster|S f
Dark Elf Changeling|small-humanoid|3.5|magic; night sight; stealth|caster stealth|S f
Orc Warrior|humanoid|6.5|great axe; rage; war cry|brute|H f
Orc Shaman|humanoid|6|blood magic; totems; heal|caster|H f
Lizardman Warrior|humanoid|6.5|spear; shield; swim|tank|H f
Harpy|winged-humanoid|5.5|feathered arms; dive; song|swift|H f
Dark Elf|humanoid|5.5|dark magic; stealth; long life|human caster stealth|H a
Ogre|humanoid|10|club; strength; eat anything|brute tank|f
Orc Warlord|humanoid|7|warband; rage; great axe|human brute swarm|H f
Dragonewt|humanoid|6.5|scales; small wings; breath|human tank caster|H f
Harpy Queen|winged-humanoid|5.5|feathered arms; song; dive|human swarm swift|H f
Dark Elf Blademaster|humanoid|6|twin blades; shadow step; poison|human stealth swift|H a
Troll|humanoid|11|regrow; strength; stone at sunrise|brute tank|f
Orc King|humanoid|7.5|rule the orc nation; rage; war|human swarm brute|H f!unite the clans
Matriarch of the Dark|humanoid|6|dark magic; rule the underdark; spiders|human caster swarm|H f
Storm Harpy|winged-humanoid|6|thunder wings; storms; dive|human caster swift|H f
Giant|giant|25|boulders; strength; stomp|brute tank|f
""",
}

def slug(n):
    return re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')

def parse(fam, text):
    out = []
    for line in text.strip().splitlines():
        name, body, size, skills, roles, *fl = line.split('|')
        flags = fl[0] if fl else ''
        need = flags.split('!', 1)[1] if '!' in flags else ''
        flags = flags.split('!', 1)[0]
        towns = {'a': 'accepted', 'h': 'hidden', 'f': 'feared', 'x': 'hunted'}
        t = next((towns[c] for c in flags.split() if c in towns), 'hunted')
        out.append(dict(id=slug(name), name=name, family=fam, start='S' in flags.split(), human_form='H' in flags.split(), body=body,
                        size_ft=float(size), skills=[s.strip() for s in skills.split(';')], roles=roles.split(), towns=t, needs=need))
    return out

forms = []
for fam, text in FAMILIES.items():
    fs = parse(fam, text)
    # stages: starts 1; the rest by place in the list and size of their tree: split into four equal bands (2..5)
    rest = [f for f in fs if not f['start']]
    for f in fs:
        if f['start']:
            f['stage'] = 1
    for i, f in enumerate(rest):
        f['stage'] = 2 + min(3, i * 4 // len(rest))
    # forms with a deed are legends: last stage
    for f in rest:
        if f['needs']:
            f['stage'] = 5
    forms += fs

byfam = {}
for f in forms:
    byfam.setdefault(f['family'], []).append(f)

# wiring: each form evolves into every next-stage form of its family that shares a role (and human forms only from
# human-leaning or matching roles); never fewer than two choices while a next stage exists; skipping a stage is
# allowed into the last stage
for fam, fs in byfam.items():
    for f in fs:
        nxt = [g for g in fs if g['stage'] == f['stage'] + 1]
        if not nxt:
            nxt = [g for g in fs if g['stage'] > f['stage']]
            nxt = [g for g in nxt if g['stage'] == min((h['stage'] for h in nxt), default=0)]
        picks = [g for g in nxt if set(g['roles']) & set(f['roles'])]
        for g in sorted(nxt, key=lambda g: -len(set(g['roles']) & set(f['roles']))):
            if len(picks) >= 2:
                break
            if g not in picks:
                picks.append(g)
        # legends (stage 5) are open to any stage-4 form of the family
        f['evolves_to'] = [dict(to=g['id'], level=LEVELS[g['stage']], needs=g['needs']) for g in picks]

# every form is reachable: one left out gets the two closest forms of the stage before it (by shared roles)
for fam, fs in byfam.items():
    for g in fs:
        if g['start'] or any(e['to'] == g['id'] for f in fs for e in f['evolves_to']):
            continue
        prev = [f for f in fs if f['stage'] < g['stage']]
        top = max(f['stage'] for f in prev)
        prev = sorted([f for f in prev if f['stage'] == top], key=lambda f: -len(set(f['roles']) & set(g['roles'])))
        for f in prev[:2]:
            f['evolves_to'].append(dict(to=g['id'], level=LEVELS[g['stage']], needs=g['needs']))

# crossings into other trees (deeds that change what you are)
CROSS = [('vampire', 'vampire-bat-lord', 'drink from a bat lord'), ('ghost', 'shade', 'lose your light'),
         ('skeleton-mage', 'grimoire', 'bind your soul to a book'), ('kobold-chief', 'dragonewt', 'serve a dragon'),
         ('wyrmling', 'bone-dragon-hatchling', 'die and rise'), ('fox-kit', 'spirit-fox', 'die and rise'),
         ('giant-centipede', 'arachne', 'eat a spider queen'), ('doll', 'puppet', 'steal a voice'),
         ('frogman', 'mermaid', 'find the sea'), ('imp', 'fallen-angel', 'repent'), ('shadow', 'shadow-wolf', 'run with wolves')]
idx = {f['id']: f for f in forms}
for a, b, deed in CROSS:
    if a in idx and b in idx and idx[b]['stage'] > idx[a]['stage']:
        idx[a]['evolves_to'].append(dict(to=b, level=LEVELS[idx[b]['stage']], needs=deed))

for f in forms:
    f['weak_to'] = ''
    f.pop('needs')

ids = [f['id'] for f in forms]
dupes = sorted({i for i in ids if ids.count(i) > 1})
assert not dupes, dupes
out = {'about': 'Neverdeep: every monster you can start as (start: true) or evolve into, in five stages (levels 10, 25, 45, 70). Each '
                'evolution can go to any next-stage form of the family that shares a role; needs is an extra deed (empty: none). '
                'On every evolution the player also picks an Aspect. Sizes in feet. towns: accepted, hidden (passes if disguised), feared, hunted.',
       'families': list(FAMILIES), 'aspects': {k: {'gives': v[0], 'weak_to': v[1]} for k, v in ASPECTS.items()}, 'forms': forms}
json.dump(out, open(sys.argv[1], 'w'), indent=1)
paths = 0
def count(i, seen=()):
    f = idx[i]
    if not f['evolves_to']:
        return 1
    return sum(count(e['to']) for e in f['evolves_to'])
starts = [f for f in forms if f['start']]
total = sum(count(s['id']) for s in starts)
print(len(forms), 'forms,', len(starts), 'starts,', total, 'paths from start to end (x', len(ASPECTS), 'aspects at each of up to 4 steps)')
