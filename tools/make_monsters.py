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
links Jelly>Swarm Sticky, Acid>Shadow Swarm, Metal>Sticky Acid, Shadow>Acid Sticky, Swarm>Jelly Acid, Sticky>Jelly Metal
track Jelly|swift caster|S
 Slime|blob|1|absorb; squeeze through gaps; split|
 Bubble Slime|blob|2|float; burst; carry others|
 Prism Slime|blob|4|refract light; beams; split colors|
 Slime Maiden|humanoid|5.5|shape-shift; charm; copy a skill|H h
 Slime Sovereign|humanoid|6.5|any shape; rule slimes; copy any skill|H h !rule a slime kingdom
names Slime, Soft Slime, Bubble Slime, Float Slime, Glow Slime, Prism Slime, Rainbow Jelly, Light Gel, Mirror Gel, Gel Sprite, Slime Maiden^, Slime Dancer^, Slime Sorceress^, Gel Enchantress^, Prism Maiden^, Slime Princess^, Slime Queen^, Slime Empress^, Prism Sovereign^, Slime Sovereign^
track Acid|brute|S
 Acid Slime|blob|1|absorb; acid touch; melt armor|
 Great Slime|blob|4|engulf; absorb; bounce|
 Devouring Slime|blob|8|devour; copy a skill; grow|
 Demon Slime|blob|15|devour; demon magic; copy any skill|
 Primordial Ooze|blob|60|first life; make slimes; unkillable| !absorb 100 kinds of monster
names Acid Slime, Sour Slime, Bile Slime, Corrosive Slime, Great Slime, Gulping Slime, Big Mouth Slime, Glutton Slime, Devouring Slime, Ravenous Ooze, Swallower, Melt Ooze, Demon Slime, Hell Ooze, Abyssal Glutton, World Eater Slime, Calamity Ooze, Plague Sea, Ooze of Endings, Primordial Ooze
track Metal|tank swift|S
 Metal Slime|blob|1|absorb; hard shell; flee fast|
 Iron Jelly|blob|5|steel skin; reflect blows; heavy|
 Slime Knight|humanoid|6|jelly armor; reform; sword of goo|H f
 Ooze Colossus|blob|25|engulf a house; tidal body; regrow|
names Metal Slime, Tin Slime, Copper Slime, Bronze Slime, Iron Slime, Iron Jelly, Steel Jelly, Silver Slime, Gold Slime, Mithril Gel, Slime Squire^, Slime Knight^, Gel Paladin^, Quicksilver Knight^, Liquid Champion^, Ooze Golem, Ooze Giant, Ooze Titan, Ooze Colossus, Ocean of Steel
track Shadow|stealth|S
 Shadow Ooze|blob|1|absorb; hide in shadow; drain|
 Phantom Gel|blob|5|turn invisible; pass under doors; poison|
 Void Slime|blob|8|swallow magic; drain mana; phase|
 Abyss Ooze|blob|20|swallow light; drain souls; phase|
names Shadow Ooze, Dark Drop, Gloom Slime, Night Gel, Phantom Gel, Ghost Slime, Mist Ooze, Hollow Slime, Void Slime, Null Ooze, Mana Eater, Spell Drinker, Star Swallower, Eclipse Ooze, Dark Sea, Abyss Ooze, Abyss Tide, Night Ocean, Void Sea, The Endless Dark
track Swarm|swarm caster|
 Swarm Slime|blob|1|split into many; rejoin; overwhelm|
 Hive Ooze|blob|10|bud children; share their eyes; swarm|
 King Slime|blob|9|crown; command slimes; crush|
 Slime Lord|humanoid|6|shape-shift; copy any skill; absorb|H h
names Twin Slime, Swarm Slime, Slime Brood, Bud Mother, Hive Ooze, Slime Colony, Slime Captain, King Slime, Crowned Slime, Slime Regent, Slime Lord^, Slime Warlord^, Slime Duke^, Slime Grand Duke^, Slime Archduke^, Slime High King^, Slime Emperor^, Many-in-One^, Mother of All Slimes
track Sticky|stealth tank|
 Sticky Slime|blob|3|web glue; trap; climb walls|
 Mimic Slime|blob|2|copy a shape; disguise; absorb|
 Gel Weaver|blob|6|glue webs; snare armies; climb|
names Sticky Slime, Glue Slime, Tar Slime, Web Gel, Trap Ooze, Mimic Slime, Copy Gel, Shape Thief, Gel Weaver, Snare Ooze, Amber Slime, Amber Tomb, Fossil Ooze, Ancient Amber, Stasis Gel, Glue Tide, Binding Sea, Eternal Amber, The Still Ooze
"""
FAMILIES['crawlers'] = """
depth 16
links Weaver>Hunter, Hunter>Weaver
track Weaver|stealth caster|S
 Spider|crawler|1|webs; poison bite; climb walls|
 Weaver Spider|crawler|4|threads that cut; webs; poison|
 Phase Spider|crawler|5|blink; webs between worlds; poison|
 Arachne|half-spider|8|webs; poison; thread magic|H f
 Silk Empress|half-spider|9|thread magic; puppet foes; webs|H f
names Spider, Web Spinner, Silk Spider, Orb Weaver, Weaver Spider, Thread Cutter, Phase Spider, Blink Weaver, Dream Weaver, Half-Spider^, Arachne^, Arachne Sorceress^, Thread Witch^, Fate Spinner^, Silk Queen^, Silk Empress^
track Stinger|tank brute|S
 Scorpion|crawler|1|stinger; burrow; hard plates|
 Armored Scorpion|crawler|6|plates; crush claws; stinger|
 Deathstalker|crawler|8|stinger; burrow; death venom|
 Scorpion Knight|half-scorpion|8|stinger lance; plate armor; burrow|H f
names Scorpion, Sand Scorpion, Rock Scorpion, Iron Scorpion, Armored Scorpion, Siege Scorpion, Deathstalker, Dune Terror, Venom Crown, Scorpion Squire^, Scorpion Knight^, Desert Champion^, Sand Warlord^, Scorpion General^, Dune Sovereign^, Scorpion Emperor^
track Coil|swift brute|S
 Centipede|serpent|2|many legs; paralyze bite; coil|
 Giant Centipede|serpent|14|coil; paralyze; tunnel|
 Bone Centipede|serpent|18|bone armor; coil; tunnel|
 Earth Wyrm Centipede|serpent|60|swallow; tunnel mountains; poison|
names Centipede, Long Centipede, Red Centipede, Iron Centipede, Giant Centipede, Tunnel Centipede, Cave Crawler, Bone Centipede, Ossuary Crawler, Deep Crawler, Stone Eater, Earth Wyrm Centipede, Mountain Coil, Abyss Centipede, Continent Coil, World Root Centipede
track Colony|swarm tank|S
 Ant|crawler|1|carry ten times its weight; call the colony; acid spray|
 Ant Soldier|crawler|4|mandibles; acid; dig|
 Ant General|crawler|7|command; acid; war cry|
 Ant Queen|humanoid|6|command the colony; build; acid|H f
 Hive Sovereign|humanoid|7|one mind with the colony; build cities; acid|H f !found a colony of 1000
names Ant, Worker Ant, Fire Ant, Ant Soldier, Bulldog Ant, Ant Sergeant, Ant Captain, Ant General, Ant Marshal, Ant Princess^, Ant Queen^, Brood Queen^, Colony Matriarch^, Empire Queen^, Hive Mind^, Hive Sovereign^
track Hunter|swift stealth|
 Jumping Spider|crawler|2|leap; pounce; keen eyes|
 Trapdoor Spider|crawler|3|burrow; ambush; snap|
 Mantis Blade|crawler|7|scythe arms; lightning cuts; hide|
 Widow Matriarch|crawler|8|brood; venom; webs|
 Spider Queen|crawler|20|brood; webs; mind threads| !lead a nest
names Jumping Spider, Wolf Spider, Trapdoor Spider, Ambush Spider, Young Mantis, Mantis, Mantis Blade, Blade Dancer Mantis, Widow Spider, Black Widow, Widow Matriarch, Brood Mother, Nest Queen, Spider Queen, Queen of the Deep Nest
"""
FAMILIES['undead'] = """
depth 18
links Bone>Gravemage, Gravemage>Bone, Rot>Hunger, Hunger>Blood Rot, Vermin>Bone, Blood>Gravemage
track Bone|tank brute|S
 Skeleton|skeleton|6|wear any armor; rebuild from bones; no breath|
 Skeleton Knight|skeleton|6.5|armor; death charge; raise bones|
 Death Knight|skeleton|7.5|death blade; undead steed; fear|
 Dread Champion|skeleton|8|cursed greatsword; fear; unbreakable|
names Skeleton, Rattling Bones, Skeleton Soldier, Skeleton Guard, Skeleton Warrior, Bone Knight, Skeleton Knight, Grave Knight, Black Bone Knight, Death Knight, Doom Knight, Hell Knight, Dread Champion, Dread Marshal, Bone Warlord, Death General, Lord of Graves, Death's Blade
track Gravemage|caster|
 Skeleton Mage|skeleton|6|dark bolt; bone shield; raise bones|
 Lich|skeleton|6.5|dark magic; phylactery; raise the dead|
 Elder Lich|skeleton|7|the highest magic; aura of death; command undead|H h
 Death Emperor|skeleton|8|rule the dead; death magic; time stop|H h !keep a kingdom of the dead
names Skeleton Mage, Bone Caller, Grave Speaker, Necro Adept, Bone Necromancer, Lich Apprentice, Lich, Frost Lich, Bone Archmage, Elder Lich^, Lich Lord^, Death Sage^, Arch-Lich^, Lich Sovereign^, Death Emperor^, Undying Emperor^, King of the Last Night^
track Rot|brute swarm|S
 Zombie|humanoid|6|hard to kill; infecting bite; strength|
 Plague Zombie|humanoid|6|plague cloud; burst; infect|
 Flesh Golem|humanoid|10|stitched strength; slam; unfeeling|
 Plague Lord|humanoid|8|plague; command zombies; rot|
names Zombie, Shambler, Rotting Corpse, Bloated Zombie, Plague Zombie, Plague Carrier, Corpse Brute, Stitched Brute, Flesh Golem, Abomination, Corpse Hill, Plague Bringer, Plague Lord, Rot King, Pestilence Lord, Death Tide, Necropolis Walker, The Rotting Mountain
track Hunger|swift brute|S
 Ghoul|humanoid|5.5|eat to heal; paralyze claws; see in the dark|
 Ghoul Stalker|humanoid|5.5|stalk; leap; paralyze|
 Ghoul Lord|humanoid|7|devour; pack of ghouls; rot|
 Corpse Eater King|humanoid|8|devour to grow; command ghouls; rot aura|
names Ghoul, Grave Robber Ghoul, Ghast, Crypt Ghoul, Ghoul Stalker, Ghoul Hunter, Feaster, Ghoul Alpha, Ghoul Lord, Corpse Eater, Corpse Eater King, Wendigo, Frost Wendigo, Great Wendigo, Hunger Lord, Famine Lord, Devourer of Cities, Endless Hunger
track Vermin|swarm stealth|S
 Bone Rat|small-beast|1|tiny; gnaw; swarm|
 Bone Hound|beast|4|bone fangs; pack; track|
 Bone Dragon Hatchling|dragon|12|bone breath; flight; fear|
 Bone Dragon|dragon|50|bone breath; flight; fear|
 Dread Wyrm|dragon|90|death breath; shadow flight; raise armies| !slay a living dragon
names Bone Rat, Bone Pup, Bone Hound, Grave Hound, Bone Wolf, Bone Raptor, Bone Drake, Bone Dragon Hatchling, Bone Wyvern, Bone Dragon, Grave Dragon, Death Drake, Ossuary Wyrm, Ruin Dragon, Dread Wyrm, Doom Wyrm, Black Sun Dragon, Dragon of the Last Day
track Blood|stealth human caster|S
 Vampire Spawn|humanoid|5.5|drink blood; mist step; charm|H h
 Vampire|humanoid|6|blood magic; bats; charm|H h
 Vampire Countess|humanoid|6|blood magic; charm; mist|H h
 True Ancestor|humanoid|6|blood magic; walk in sunlight; command vampires|H h
names Vampire Spawn^, Fledgling Vampire^, Night Walker^, Blood Drinker^, Vampire^, Vampire Knight^, Vampire Noble^, Vampire Baron^, Vampire Count^, Vampire Duke^, Vampire Prince^, Elder Vampire^, Blood Lord^, Ancient Vampire^, Vampire Progenitor^, True Ancestor^, Sunwalker^, Night Sovereign^
"""
FAMILIES['spirits'] = """
depth 15
links Light>Pack Fallen, Haunt>Noise Fallen, Noise>Haunt Pact, Fallen>Haunt Pact, Pact>Fallen, Pack>Light
track Light|caster swift|S
 Wisp|spirit|1|light; float; lure|
 Lantern Spirit|spirit|2|bright light; guide; burn|
 Grave Warden|spirit|9|guard the dead; chains; heal|
 Angel|winged-humanoid|6|white feathered wings; holy light; flight|H a !save a town
 Seraph|winged-humanoid|7|six wings; judgment; holy fire|H a !be forgiven by a god
names Wisp, Glow Wisp, Lantern Spirit, Candle Spirit, Guiding Light, Dawn Spirit, Sun Mote, Grave Warden, Light Warden, Halo Spirit, Angel^, Archangel^, Throne Angel^, Seraph^, Seraph of Dawn^
track Haunt|stealth|S
 Ghost|spirit|5|pass through walls; possess; chill touch|
 Wraith|spirit|7|drain life; shadow step; possess|
 Specter|spirit|8|fear; possess; drain|
 Nightmare|spirit|10|walk in dreams; fear; feed on terror|
names Ghost, Lost Soul, Wandering Ghost, Cold Ghost, Wraith, Grave Wraith, Specter, Dread Specter, Soul Reaper, Nightmare, Night Terror, Dream Haunter, Nightmare Lord, Terror Incarnate, The Fear
track Noise|caster brute|S
 Poltergeist|spirit|3|throw things; invisible; scare|
 Banshee|spirit|6|death wail; float; foresee death|
 Storm Spirit|spirit|7|lightning; fly; scream|
 Haunt Lord|spirit|8|haunt a house; many ghosts; fear|
 Ghost Emperor|spirit|12|command every ghost; possess an army; fear|
names Poltergeist, Rattler, Shrieker, Wailing Spirit, Banshee, Grave Banshee, Storm Spirit, Thunder Wail, Haunt Lord, Haunted Hall, Ghost Choir, Ghost Legion, Ghost King, Ghost Emperor, Voice of the Dead
track Fallen|human caster|
 Shade|spirit|6|hide in shadow; drain; copy shapes|
 Fallen Angel|winged-humanoid|6|black feathered wings; dark light; flight|H f
 Spirit Lord|humanoid|6|command spirits; possess; float|H h
names Shade, Dim Shade, Shadow Soul, Shade Walker, Shade Lord^, Fallen^, Fallen Angel^, Dark Herald^, Black Wing^, Fallen Seraph^, Spirit Lord^, Lord of Shades^, Eclipse Angel^, Last Star^
track Pact|human brute|
 Phantom Knight|spirit|7|ghost blade; pass through; charge|
 Demon|winged-humanoid|7|horns and wings; hellfire; contracts|H x
 Demon King|winged-humanoid|8|hellfire; command demons; contracts|H x
names Phantom Knight, Phantom Lancer, Bound Spirit, Pact Spirit, Imp Soul, Lesser Fiend, Fiend^, Demon^, Demon Knight^, Greater Demon^, Demon Duke^, Demon Prince^, Demon King^, Lord of Contracts^
track Pack|swarm swift|
 Will-o-Pack|spirit|1|many lights; lure; swarm|
 Spirit Fox|spirit|4|illusions; fox fire; float|
 Sky Choir|spirit|6|a hundred voices; song magic; float|
names Will-o-Pack, Spirit Lights, Fox Spirit, Ghost Fox, Moon Spirit, Spirit Pack, Song Spirit, Sky Choir, Star Choir, Heaven's Choir, Aurora Spirit, Aurora Host, Sky Host, Host of the Heavens
"""
FAMILIES['goblin-kin'] = """
depth 14
links Tribe>Hob Knife Hex, Hob>Tribe, Hex>Tribe, Knife>Tribe Hob
track Tribe|swarm stealth|S
 Goblin|small-humanoid|3|tribe; traps; scavenge|
 Goblin Rider|small-humanoid|3|ride a wolf; spear; raid|
 Goblin Lord|humanoid|7|command; build a village; war|
 Goblin King|humanoid|7|rule goblin nations; diplomacy; war|H f !unite three tribes
names Goblin, Goblin Scrapper, Goblin Raider, Goblin Rider, Wolf Rider, Goblin Boss, Goblin Chief, Goblin Lord, Goblin Warchief, Goblin High Lord^, Goblin King^, Goblin Emperor^, Hundred-Tribe King^, King of the Green Sea^
track Hob|brute tank|
 Hobgoblin|humanoid|6|weapons; war cry; drill|
 Bugbear|humanoid|7|ambush; great club; strength|
 Hobgoblin Warlord|humanoid|7.5|drill troops; siege; war cry|
 Oni|humanoid|7.5|horns; great strength; thunder|H f
 Oni Lord|humanoid|9|thunder; great strength; rule oni|H f
names Hobgoblin, Hob Soldier, Hob Veteran, Bugbear, Bugbear Brute, Hob Captain, Hobgoblin Warlord, Hob General, Ogre-Blooded^, Oni^, Red Oni^, Thunder Oni^, Oni Lord^
track Tunnels|swarm tank|S
 Kobold|small-humanoid|3|dig; traps; sense gold|
 Kobold Trapper|small-humanoid|3|traps; mines; tunnels|
 Kobold Chief|humanoid|4.5|mines; traps; tribe|
 Kobold Dragon-Priest|small-humanoid|3.5|fire prayers; dragon talk; heal|
names Kobold, Kobold Digger, Kobold Miner, Kobold Trapper, Mine Warden, Kobold Sapper, Kobold Chief, Kobold Elder, Kobold Dragon-Priest, Dragon Speaker^, Dragon Herald^, Kobold High Priest^, Dragon's Voice^, Dragonbound Lord^
track Hex|caster|
 Goblin Shaman|small-humanoid|3|curses; heal; totems|
 Goblin Sage|humanoid|6|great curses; foresight; potions|H f
 Hex Witch|humanoid|6|hexes; familiars; brew|H f
names Goblin Shaman, Goblin Hexer, Totem Keeper, Bone Shaman, Goblin Sage^, Goblin Seer^, Hex Witch^, Curse Weaver^, Hex Mother^, Grand Witch^, Coven Queen^, Witch of the Bog^, Mother of Curses^
track Infernal|caster brute|S
 Imp|small-humanoid|2|small fire; fly; mischief|
 Lesser Demon|winged-humanoid|5|fire; fly; contracts|
 Hellhound Rider|humanoid|6|ride a hellhound; fire lance; charge|
 Archdemon|winged-humanoid|8|hellfire; command demons; contracts|H x
 Demon Lord|winged-humanoid|9|hellfire; armies of demons; contracts|H x !take a throne
names Imp, Fire Imp, Pit Imp, Flame Imp, Lesser Demon, Hell Scout, Hellhound Rider, Brimstone Knight, Fire Fiend, Archdemon^, Pit Lord^, Infernal Duke^, Demon Lord^, Lord of the Burning Throne^
track Knife|stealth swift|
 Goblin Assassin|small-humanoid|3.5|poison blades; vanish; climb|
 Shadow Oni|humanoid|7.5|horns; shadow step; blades|H f
names Goblin Sneak, Goblin Cutthroat, Goblin Assassin, Night Knife, Shadow Goblin, Silent Blade^, Shadow Oni^, Ghost Blade Oni^, Mist Oni^, Oni Assassin^, Night Oni^, Blade Master Oni^, Thousand-Cut Oni^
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
links Scale>Dragonblood, Wyrm>Dragonblood Tide, Dragonblood>Wyrm, Serpent>Coil, Coil>Serpent, Flame>Wyrm Dragonblood, Tide>Wyrm Dragonblood
track Scale|tank stealth|S
 Lizard|reptile|2|climb; tail drop; scales|
 Gecko Climber|reptile|3|stick to walls; camouflage; quick|
 Armored Drake|reptile|12|plate scales; charge; tail club|
 Lizardman Chief|humanoid|7|spear; swim; tribe|H f
names Lizard, Rock Lizard, Gecko, Gecko Climber, Wall Runner, Chameleon, Spined Lizard, Monitor Lizard, Armored Lizard, Shell Lizard, Armored Drake, Bastion Drake, Scaled Scout^, Scaled Warrior^, Lizardman Chief^, Scale Warden^, Scale Marshal^, Scale King^, Dragon-Scaled Lord^, Lord of Scales^
track Wyrm|brute caster|S
 Wyrmling|reptile|2|tiny breath; scales; hoard sense|
 Drake|reptile|10|breath; scales; charge|
 Wyvern|dragon|25|flight; poison tail; breath|
 Dragon|dragon|60|great breath; flight; dragon magic|
 Elder Dragon|dragon|120|ancient magic; breath that melts stone; rule the sky| !live 1000 years
names Wyrmling, Little Drake, Young Drake, Drake, Fire Drake, Great Drake, Young Wyvern, Wyvern, Sky Wyvern, Young Dragon, Dragon, Adult Dragon, Great Dragon, Elder Dragon, Ancient Dragon, Sky Tyrant, Dragon Emperor, Primal Dragon, Star Dragon, Dragon of Beginnings
track Dragonblood|human brute|
 Frill Lizard|reptile|4|scare frill; spit; run|
 Dragonkin|winged-humanoid|6.5|wings and horns; breath; scales|H f !take a human form
 Dragon Sovereign|winged-humanoid|7|dragon magic; command dragons; breath|H f !defeat an elder dragon
names Frill Lizard, Fire Frill, Dragon-Touched, Ember Scale, Half-Dragon^, Dragonkin^, Dragonkin Knight^, Dragonkin Mage^, Dragon Rider^, Wyrm Knight^, Dragon Knight^, Dragonkin Lord^, Dragon Sage^, Dragon Prince^, Dragon Duke^, Dragon King^, Dragon Monarch^, Dragon Sovereign^, Lord of All Dragons^
track Serpent|stealth swift|S
 Snake|serpent|3|venom; coil; heat sight|
 Viper Lord|serpent|20|great venom; coil; hypnosis|
 Hydra|serpent|40|many heads; regrow; venom|
 World Serpent|serpent|500|circle the land; venom seas; shed the world| !swallow a hydra
names Snake, Grass Snake, Viper, Pit Viper, Cobra, King Cobra, Great Serpent, Viper Lord, Venom Wyrm, Twin-Headed Serpent, Three-Headed Serpent, Hydra, Great Hydra, Elder Hydra, Hydra Lord, Land Serpent, Sky Serpent, Ocean Coil, World Serpent, The Coil Around the World
track Coil|human caster|
 Lamia|half-serpent|12|coil; charm; venom|H f
 Naga|half-serpent|15|water magic; coil; venom|H f
 Gorgon|half-serpent|8|stone gaze; snake hair; venom|H x
names Serpent Spirit, Snake Familiar, Hooded Serpent, Lamia^, Lamia Dancer^, Lamia Sorceress^, Naga^, Naga Warrior^, Naga Priestess^, Naga Queen^, Gorgon^, Gorgon Sister^, Stone-Eyed Queen^, Serpent Matriarch^, Coil Empress^, Serpent Sage^, Mother of Serpents^, Serpent Goddess^, Coil of Eternity^
track Flame|caster tank|S
 Salamander|reptile|2|fire skin; swim; regrow|
 Fire Salamander|reptile|6|fire; lava swim; regrow|
 Basilisk|reptile|12|stone gaze; venom; scales|
 Magma Drake|reptile|18|lava breath; magma skin; dig|
names Salamander, Ember Newt, Fire Newt, Fire Salamander, Lava Newt, Magma Salamander, Basilisk, Stone-Gaze Basilisk, Fire Basilisk, Cockatrice, Magma Drake, Lava Drake, Volcano Drake, Ash Wyrm, Cinder Wyrm, Inferno Wyrm, Caldera Lord, Molten King, Living Volcano, Heart of the Mountain
track Tide|swift brute|
 Sea Drake|reptile|12|swim; water breath; scales|
 Storm Drake|dragon|30|thunder breath; flight; storms|
names River Drake, Sea Drake, Reef Drake, Wave Drake, Tide Drake, Storm Drake, Thunder Drake, Squall Wyrm, Tempest Wyrm, Storm Dragon, Hurricane Dragon, Sky Sea Dragon, Monsoon Dragon, Tide Dragon, Abyss Dragon, Deep Sea Dragon, Ocean Dragon, Storm Sovereign Dragon, Dragon of the Endless Storm
"""
FAMILIES['plants'] = """
depth 14
links Wood>Grove, Bloom>Grove, Thorn>Bloom Maw, Grove>Wood Bloom, Maw>Thorn Bloom
track Wood|tank caster|S
 Sapling|plant|2|root; photosynthesis; bark skin|
 Treant|plant|15|great strength; roots; forest talk|
 Elder Treant|plant|40|forest command; earthquake roots; ancient|
names Sapling, Twig Walker, Young Tree, Oak Sprout, Bark Guard, Treant, Oak Treant, Iron Bark, Forest Warden, Old Treant, Elder Treant, Ancient Oak, World Root, Tree of Ages
track Bloom|caster stealth|S
 Mandrake|plant|1|scream; potion root; hide in soil|
 Bloom Spirit|plant|3|healing pollen; float; charm|
 Alraune|flower-humanoid|6|charm scent; vines; poison pollen|H f
 World Flower|plant|20|bloom magic; heal a land; charm| !heal a dying forest
names Mandrake, Sprout, Bud, Blossom Sprite, Bloom Spirit, Petal Dancer, Alraune^, Rose Alraune^, Lily Maiden^, Flower Witch^, Garden Queen^, Bloom Empress^, Spring Herald^, World Flower
track Spore|swarm caster|S
 Mushroom Folk|plant|2|spores; sleep cloud; grow back|
 Glowcap Colony|plant|1|many glowing mushrooms; spores; light|
 Fungal Lord|plant|8|spore army; mind spores; rot|
 Mycelium Mind|plant|30|a mind under the forest; spores; control|
names Mushroom Folk, Puffball, Spore Walker, Glowcap, Glowcap Colony, Mold Crawler, Fungal Knight, Fungal Lord, Spore King, Mycelium Web, Mycelium Mind, Fungal Forest, Spore Cloud, The Hidden Network
track Thorn|brute stealth|S
 Thorn Vine|plant|3|thorns; grab; climb|
 Briar Beast|plant|6|thorn armor; charge; grab|
 Strangler Fig|plant|12|wrap; crush; climb towers|
 Thorn Knight|humanoid|7|thorn armor; vine whip; regrow|H f
names Thorn Vine, Briar, Bramble Crawler, Briar Beast, Thorn Wolf, Strangler Vine, Strangler Fig, Tower Vine, Thorn Warden^, Thorn Knight^, Briar Lord^, Rose Knight^, Thorn Champion^, King of Thorns^
track Grove|human caster|
 Dryad|humanoid|5.5|nature magic; tree step; heal|H a
 Forest Queen|humanoid|6|command the forest; nature magic; heal|H a !tend a sacred tree
names Leaf Sprite, Grove Spirit, Dryad^, Dryad Healer^, Grove Keeper^, Forest Druid^, Oak Sage^, Grove Mother^, Forest Lady^, Forest Queen^, Green Oracle^, Mother of the Wood^, Heart of the Forest^
track Maw|brute tank|
 Venus Trap|plant|8|snap jaws; lure; digest|
 Cactus Guard|plant|6|spines; water store; stand firm|
 Rotwood Horror|plant|14|rot; roots; drain|
names Snapper Plant, Venus Trap, Pitcher Maw, Cactus Guard, Spine Cactus, Desert Bastion, Rotwood, Rotwood Horror, Blight Tree, Gallows Tree, Devouring Grove, Bog Maw, The Hungry Forest
"""
FAMILIES['constructs'] = """
depth 15
links Strings>Gears, Gears>Strings, Blade>Steel
track Hoard|stealth brute|S
 Mimic|construct|2|disguise as a chest; ambush; eat loot|
 Greater Mimic|construct|6|disguise as anything; swallow; loot magic|
 Door Mimic|construct|7|be a door; swallow; trap a room|
 Treasure Lord|humanoid|6|wear its hoard; gold magic; disguise|H h !eat 1000 items
 Dungeon Heart|construct|20|be a whole dungeon; traps; spawn monsters| !eat a dungeon core
names Mimic, Chest Mimic, Coffer Mimic, Greater Mimic, Barrel Mimic, Door Mimic, Room Mimic, Vault Mimic, Treasure Hoarder, Gold Eater, Treasure Lord^, Hoard King^, Vault Sovereign^, Dungeon Heart, Living Dungeon
track Steel|tank brute|S
 Living Armor|construct|6|armor body; no breath; parry|
 Dullahan|humanoid|7|headless; death steed; cursed blade|f
 Black Knight Shell|construct|8|cursed plate; charge; unbreakable|
names Living Armor, Empty Helm, Rusted Armor, Haunted Armor, Iron Sentinel, Dullahan, Headless Rider, Black Knight Shell, Cursed Armor, Armor of the Fallen, Doom Armor, Infernal Plate, Warden Armor, Armor of Ages, The Last Armor
track Golem|tank|S
 Clay Golem|construct|6|reshape; heavy; mend with clay|
 Stone Golem|construct|10|stone body; smash; endure|
 Iron Golem|construct|12|iron body; smash; immune to magic|
 Rune Golem|construct|14|rune beams; shield; repair|
 Mithril Colossus|construct|40|unbreakable; smash; shield allies|
names Clay Golem, Mud Golem, Brick Golem, Stone Golem, Granite Golem, Iron Golem, Steel Golem, Rune Golem, Arcane Golem, Mithril Golem, Adamant Golem, Siege Golem, Mithril Colossus, Fortress Colossus, Titan Engine
track Strings|stealth caster|S
 Doll|construct|2|strings; tiny; mimic voices|
 Puppet|construct|3|strings; mimic people; hide|
 Arcane Doll|construct|3|spell strings; float; curse|
 Puppet Master|humanoid|6|command puppets; strings; mimic people|H h
names Doll, Rag Doll, Porcelain Doll, Puppet, Marionette, Arcane Doll, Hex Doll, Living Doll^, Puppeteer^, Puppet Master^, String Lord^, Theater Lord^, Grand Puppeteer^, Master of Strings^, Fate's Puppeteer^
track Gears|human swift swarm|
 Clockwork Spider|construct|3|gears; climb; repair|
 Automaton|humanoid|5.5|clockwork; tools in its arms; never tires|H a !find a heart
 Machine God|humanoid|7|command machines; forge; clockwork magic|H f !build a city of machines
names Clockwork Mouse, Clockwork Spider, Gear Crawler, Brass Hound, Clockwork Knight, Automaton^, Brass Maiden^, Steam Knight^, Gear Sage^, Clockwork Lord^, Machine Herald^, Forge Lord^, Machine King^, Machine God^
track Blade|swift brute swarm|
 Animated Sword|construct|4|fly; cut; dance|
 Sword Legion|construct|1|a hundred flying blades; cut; guard|
names Animated Dagger, Animated Sword, Dancing Blade, Twin Blades, Blade Swarm, Sword Ring, Spear Storm, Sword Legion, Blade Storm, Hundred Swords, Thousand Swords, Sword Rain, Blade Sky, The Endless Arsenal
"""
FAMILIES['elementals'] = """
depth 16
links Water>Ice, Ice>Water
track Fire|caster brute|S
 Ember|elemental|1|fire body; fire bolt; merge with fire|
 Fire Elemental|elemental|8|fire storm; reform; burn|
 Magma Spirit|elemental|7|lava; melt; burn|
 Ifrit|humanoid|7|fire mastery; grant wishes; fire armor|H f
 Volcano Heart|elemental|50|eruption; lava rivers; rebirth|
names Ember, Spark, Flicker, Flame Sprite, Fire Elemental, Blaze, Inferno, Magma Spirit, Lava Elemental, Fire Djinn^, Ifrit^, Flame Sultan^, Sun Ifrit^, Phoenix Flame, Volcano Heart, The First Fire
track Water|caster swift|S
 Droplet|elemental|1|water body; water bolt; merge with water|
 Water Elemental|elemental|8|tidal wave; reform; drown|
 Steam Spirit|elemental|6|scald; fog; vanish|
 Undine|humanoid|6|water mastery; heal; drown|H h
names Droplet, Puddle, Stream Sprite, Rain Spirit, Water Elemental, Wave, Steam Spirit, Mist Walker, Tide Spirit, Undine^, Water Maiden^, Lake Lady^, River Queen^, Tide Empress^, Ocean Spirit, The Endless Tide
track Earth|tank brute|S
 Pebble|elemental|1|stone body; rock throw; merge with stone|
 Earth Elemental|elemental|8|quake; stone armor; reform|
 Crystal Spirit|elemental|6|refract; shards; shield|
 Titan|giant|30|earth mastery; quake; stone body|
 Primal Avatar|giant|60|all four elements; reshape land; storms| !master all four elements
names Pebble, Stone, Rock Sprite, Boulder, Earth Elemental, Crystal Spirit, Gem Elemental, Mountain Spirit, Quake Spirit, Young Titan, Titan, Mountain Titan, Continent Titan, Primal Avatar, World Shaper, The Living Land
track Air|swift caster|S
 Gust|elemental|1|wind body; wind blade; merge with wind|
 Wind Elemental|elemental|8|tornado; reform; fly|
 Thunder Spirit|elemental|6|lightning; speed; shock|
 Sylph|humanoid|5.5|wind mastery; fly; blades of air|H h
 Storm Lord|elemental|20|storms; lightning; fly|
names Gust, Breeze, Wind Sprite, Whirlwind, Wind Elemental, Thunder Spirit, Storm Sprite, Tempest, Sylph^, Wind Dancer^, Storm Sylph^, Sky Maiden^, Storm Lord, Hurricane, Storm Emperor, The Endless Sky
track Ice|tank caster human|
 Ice Spirit|elemental|6|freeze; ice armor; slow|
 Glacier Queen|humanoid|7|ice mastery; blizzard; frozen armies|H f
names Frost Mote, Snowflake Spirit, Ice Spirit, Frost Elemental, Blizzard Spirit, Glacier Spirit, Snow Maiden^, Ice Witch^, Frost Queen^, Glacier Queen^, Winter Empress^, Frost Sovereign^, Lady of Endless Winter^, Heart of Winter, The White Silence
"""
FAMILIES['sea'] = """
depth 18
links Current>Song, Drift>Song, Reef>Song
track Swamp|swift swarm|S
 Tadpole|aquatic|1|swim; grow fast; slime skin|
 Giant Frog|beast|5|swallow; leap; poison skin|
 Frogman|humanoid|5|leap; tongue; swim|f
 Frog Sage|humanoid|5|water magic; tongue; heal|H f
names Tadpole, Polliwog, Froglet, Swamp Frog, Giant Frog, Bullfrog, Poison Frog, Bog Leaper, Frogman, Frog Warrior^, Frog Ranger^, Frog Sage^, Bog Shaman^, Swamp Elder^, Toad King^, Bog Lord^, Marsh Sovereign^, Great Frog of the Rain
track Shell|tank brute|S
 Crab|crawler|1|pincers; shell; sideways dash|
 Hermit Crab|crawler|4|any shell; hide; pinch|
 Giant Crab|crawler|10|crush; shell; bubble shield|
 Crab Knight|humanoid|7|shell armor; claw blade; swim|H f
 Fortress Crab|crawler|80|carry a castle; crush ships; shell| !carry a town on your back
names Crab, Shore Crab, Rock Crab, Hermit Crab, Spider Crab, Iron Crab, Giant Crab, Boulder Crab, Crab Squire^, Crab Knight^, Shell Paladin^, Tide Warden^, Coral Knight^, Crab Lord^, Reef King^, Fortress Crab, Island Crab, The Walking Isle
track Current|swift caster|S
 Eel|serpent|3|shock; swim; slip free|
 Storm Eel|serpent|10|chain lightning; swim; coil|
 Sea Serpent|serpent|40|storm; coil ships; shock|
 Leviathan|serpent|300|tidal wave; swallow; sea lord|
names Eel, River Eel, Spark Eel, Electric Eel, Storm Eel, Thunder Eel, Sea Snake, Sea Serpent, Great Sea Serpent, Storm Serpent, Tide Serpent, Deep Serpent, Ship Breaker, Ocean Wyrm, Abyss Serpent, Young Leviathan, Leviathan, The Deep King
track Drift|caster stealth|S
 Jellyfish|aquatic|1|sting; glow; float|
 Man o' War|aquatic|8|long stingers; drift; paralyze|
 Kraken Spawn|aquatic|12|tentacles; ink; pull under|
 Kraken|aquatic|100|sink ships; tentacles; deep call|
 Abyss Lord|aquatic|30|deep magic; darkness; command the sea| !reach the bottom of the sea
names Jellyfish, Moon Jelly, Glow Jelly, Sting Jelly, Man o' War, Box Jelly, Siphon Drifter, Kraken Spawn, Giant Octopus, Ink Lord, Kraken, Elder Kraken, Abyss Kraken, Deep Lord, Abyss Lord, Trench King, Dreamer in the Deep, The Drowned Sky
track Song|human caster|
 Mermaid|half-fish|6|song; water magic; legs on land|H h
 Siren|half-fish|6|deadly song; storms; charm|H h
 Sea Queen|half-fish|6.5|command the sea; song; storms|H f
names Sea Sprite, Pearl Spirit, Mermaid^, Mermaid Singer^, Sea Maiden^, Siren^, Storm Siren^, Tide Singer^, Pearl Princess^, Sea Witch^, Coral Queen^, Sea Queen^, Ocean Empress^, Voice of the Sea^, Mother of Tides^, Song of the Deep^, Queen of All Waters^
track Reef|swarm stealth|
 Reef Swarm|aquatic|1|a school of biters; swarm; hide in reefs|
 Coral Guardian|aquatic|12|living reef; heal the sea; armor|
names Reef Fish, Reef Swarm, Barracuda School, Young Shark, Reef Shark, Hunter Shark, Great Shark, Shark Pack, Coral Polyp, Coral Guardian, Living Reef, Reef Colossus, Coral Titan, Coral Kingdom, Great Reef Spirit, Reef Mother, The Living Sea
"""
FAMILIES['insects'] = """
depth 14
links Silk>Dust, Dust>Silk
track Silk|tank caster|S
 Larva|insect|1|eat leaves; silk; cocoon|
 Silk Worm|insect|4|silk armor; bind; cocoon|
 Emperor Moth|winged-humanoid|6|dream dust; moonlight; flight|H f !fly to the moon tower
names Larva, Grub, Silk Worm, Spinner Worm, Cocoon, Silk Moth, Silk Guardian, Silk Sage, Moonsilk Moth, Moth Herald^, Dream Moth^, Moon Moth Lord^, Emperor Moth^, Moth of the Silver Moon^
track Dust|caster stealth|S
 Moth|insect|1|fly; dust scales; night sight|
 Giant Moth|flyer|8|sleep dust; fly; light lure|
 Mothkin|winged-humanoid|5.5|moth wings; dust magic; antennae|H f
names Moth, Night Moth, Dust Moth, Lamp Moth, Giant Moth, Sleep Moth, Ghost Moth, Moon Moth, Mothkin^, Mothkin Mystic^, Dust Witch^, Lantern Lord^, Moth Queen^, Queen of Night Wings^
track Horn|tank brute|S
 Beetle|insect|1|hard shell; push; dig|
 Rhino Beetle|insect|6|horn charge; shell; lift|
 Stag Beetle|insect|6|pincer horns; shell; wrestle|
 Beetle Knight|humanoid|7|shell armor; horn lance; lift|H f
 Titan Beetle|insect|30|shell like a fortress; charge; carry towns|
names Beetle, Dung Beetle, Rhino Beetle, Stag Beetle, Iron Beetle, Goliath Beetle, Beetle Squire^, Beetle Knight^, Carapace Knight^, Beetle Champion^, Beetle General^, Titan Beetle, Fortress Beetle, Atlas Beetle
track Hive|swarm swift|S
 Bee|insect|1|sting; fly; hive call|
 Hornet|flyer|4|stinger; swarm; fly|
 Hive Queen|winged-humanoid|6|command the hive; royal jelly; sting|H f
names Bee, Worker Bee, Honey Bee, Bumblebee, Hornet, Giant Hornet, War Hornet, Hornet Captain, Hive Guard, Hive Princess^, Hive Queen^, Honey Empress^, Hive Mother^, Swarm Empress^
track Swarm|swarm caster|
 Firefly Swarm|insect|1|blinding lights; fly; swarm|
 Locust Swarm|insect|1|strip a field; swarm; fly|
 Plague Locust King|insect|10|command locusts; famine; fly|
names Firefly, Firefly Swarm, Gnat Cloud, Locust, Locust Swarm, Plague Locust, Locust Horde, Dust Storm Swarm, Plague Locust King, Famine Swarm, Sky Plague, Black Cloud, The Locust Sky
track Blade|swift brute human|
 Dragonfly|flyer|4|fast flight; snatch; keen eyes|
 Dragonfly Knight|humanoid|6|wings; spear; fast flight|H f
 Mantis Duelist|humanoid|6.5|scythe arms; parry; strike first|H f
names Dragonfly, Darter, Needle Wing, Blade Bug, Dragonfly Knight^, Wing Lancer^, Mantis Duelist^, Mantis Swordmaster^, Sky Lancer^, Blade Dancer^, Wind Blade^, Hundred-Strike Mantis^, Sky Sword Saint^
"""
FAMILIES['oddities'] = """
depth 12
links Gaze>Dream, Dream>Gaze, Dark>Glass, Glass>Dark
track Gaze|caster|S
 Floating Eyeball|oddity|1|gaze; float; see far|
 Evil Eye|oddity|4|curse gaze; float; many eyes|
 Gazer Lord|oddity|8|ten eye beams; anti-magic gaze; float|
 All-Seeing Eye|oddity|8|see everything; foresight; beams| !see every corner of the world
names Floating Eyeball, Peeper, Watcher Eye, Evil Eye, Curse Eye, Many-Eyed Orb, Gazer, Gazer Lord, Eye Sovereign, Hundred-Eyed One, All-Seeing Eye, The Eye Beyond
track Page|caster stealth|S
 Living Book|oddity|1|spells; paper cuts; read minds|
 Grimoire|oddity|2|many spells; summon; bind|
 Archive Lord|humanoid|6|all known spells; paper wings; bind|H h
 The Unwritten|oddity|6|rewrite what is; erase; ink magic| !finish the last book
names Living Book, Spellbook, Hungry Tome, Grimoire, Forbidden Grimoire, Scroll Lord, Book Golem, Archive Keeper^, Archive Lord^, Library Sovereign^, Keeper of All Words^, The Unwritten
track Dark|stealth|S
 Shadow|oddity|5|hide; stretch; steal shadows|
 Ink Stalker|oddity|5|ink body; write curses; slip through cracks|
 Shadow Sovereign|humanoid|6|shadow army; shadow step; eclipse|H h
names Shadow, Long Shadow, Shadow Stalker, Ink Blot, Ink Stalker, Night Shape, Shadow Knight^, Shadow Lord^, Shadow Sovereign^, Lord of Eclipse^, Shadow Emperor^, The Unlit^
track Glass|stealth caster human|S
 Mirror Shard|oddity|1|reflect; copy faces; cut|
 Living Painting|oddity|4|pull foes into its frame; change scenes; hide|
 Mirror Twin|humanoid|6|copy anyone; reflect spells; trade places|H h
names Mirror Shard, Hand Mirror, Mirror Imp, Living Painting, Portrait Ghost, Gallery Keeper, Mirror Twin^, Mirror Knight^, Glass Witch^, Reflection Lord^, Mirror Sovereign^, The One Behind the Glass^
track Dream|caster tank swarm|
 Puzzle Box|oddity|2|riddles; trap inside; unfold|
 Scroll Swarm|oddity|1|a flock of spells; paper storm; swarm|
 Dream Eater|oddity|7|eat dreams; sleep spell; float|
 Nightmare Eye|oddity|10|dream gaze; madness; float|
names Puzzle Box, Riddle Cube, Scroll Swarm, Dream Bubble, Dream Eater, Sleep Weaver, Nightmare Eye, Lord of Dreams, Sleep King, Dream Sovereign, The Long Sleep
"""
FAMILIES['monster-folk'] = """
depth 12
links Orc>Bloodrite Giantkin, Bloodrite>Orc
track Orc|brute tank|S
 Orc Whelp|small-humanoid|3.5|strength; rage; tough|f
 Orc Warrior|humanoid|6.5|great axe; rage; war cry|H f
 Orc Warlord|humanoid|7|warband; rage; great axe|H f
 Orc King|humanoid|7.5|rule the orc nation; rage; war|H f !unite the clans
names Orc Whelp, Orc Brawler, Orc Raider^, Orc Warrior^, Orc Berserker^, Orc Champion^, Orc Captain^, Orc Warlord^, Orc High Warlord^, Orc King^, Orc Emperor^, King of the Red Plains^
track Bloodrite|caster|
 Orc Shaman|humanoid|6|blood magic; totems; heal|H f
 Matriarch of the Dark|humanoid|6|dark magic; rule the underdark; spiders|H f
names Orc Shaman^, Blood Shaman^, Totem Speaker^, Spirit Caller^, Blood Witch^, Underdark Priestess^, Spider Priestess^, Matriarch of the Dark^, High Matriarch^, Blood Oracle^, Voice of the Old Gods^
track Lizard|tank swift|S
 Lizardman Hatchling|small-humanoid|3.5|swim; scales; spear|f
 Lizardman Warrior|humanoid|6.5|spear; shield; swim|H f
 Dragonewt|humanoid|6.5|scales; small wings; breath|H f
names Lizardman Hatchling, Lizardman Hunter^, Lizardman Warrior^, Lizardman Spearmaster^, Swamp Champion^, Dragonewt^, Dragonewt Knight^, Dragonewt Sage^, Dragonewt Chief^, Dragonewt Lord^, Dragonewt King^, Heir of the Dragon^
track Sky|swift caster|S
 Harpy Chick|small-humanoid|3.5|fly; talons; song|f
 Harpy|winged-humanoid|5.5|feathered arms; dive; song|H f
 Harpy Queen|winged-humanoid|5.5|feathered arms; song; dive|H f
 Storm Harpy|winged-humanoid|6|thunder wings; storms; dive|H f
names Harpy Chick, Harpy Fledgling, Harpy^, Harpy Hunter^, Harpy Dancer^, Wind Harpy^, Harpy Queen^, Storm Harpy^, Thunder Harpy^, Sky Matriarch^, Queen of Winds^, Storm Empress^
track Underdark|caster stealth|S
 Dark Elf Changeling|small-humanoid|3.5|magic; night sight; stealth|f
 Dark Elf|humanoid|5.5|dark magic; stealth; long life|H a
 Dark Elf Blademaster|humanoid|6|twin blades; shadow step; poison|H a
names Dark Elf Changeling, Dark Elf Initiate^, Dark Elf^, Dark Elf Scout^, Dark Elf Mage^, Dark Elf Blademaster^, Shadow Dancer^, Spider Knight^, Night Captain^, Underdark Lord^, Dark Elf Archmage^, Sovereign of the Underdark^
track Giantkin|brute tank|
 Ogre|humanoid|10|club; strength; eat anything|f
 Troll|humanoid|11|regrow; strength; stone at sunrise|f
 Giant|giant|25|boulders; strength; stomp|f
names Ogre, Ogre Brute, Ogre Chief, Troll, Cave Troll, Stone Troll, Hill Giant, Giant, Frost Giant, Storm Giant, Elder Giant
"""

# The old legends (the owner, Dec 24: "Do we have centaurs minitaurs ect"): the classics that were missing.
FAMILIES['legends'] = """
depth 12
links Unicorn>Hoof, Griffin>Riddle, Chimera>Riddle, Hound>Howl
track Hoof|swift brute|S
 Centaur|half-horse|8|gallop; bow; trample|H h
 Centaur Captain|half-horse|8.5|charge; lance; war cry|H f
 Centaur Khan|half-horse|9.5|lead the herd; charge; read the stars|H f !win the great race
names Centaur Runner^, Centaur Scout^, Centaur Archer^, Centaur Lancer^, Centaur Stargazer^, Centaur Charger^, Centaur Warden^, Centaur Captain^, Centaur Sage^, Centaur Khan^, Centaur High Khan^, Lord of the Endless Plain^
track Horn|brute tank|S
 Minotaur|humanoid|7|horns; great axe; never lost|H f
 Maze Warden|humanoid|8.5|charge; great axe; feel every step in the maze|H f
 Minotaur King|humanoid|10|rule the maze; rage; quake|H f !walk a labyrinth without a light
names Bull-Blooded^, Minotaur Brawler^, Minotaur^, Minotaur Axeman^, Minotaur Guard^, Maze Warden^, Minotaur Berserker^, Iron Horn^, Minotaur Chieftain^, Minotaur Lord^, Minotaur King^, Heart of the Maze^
track Reed|caster swift|S
 Satyr|humanoid|5.5|pipes; charm; leap|H h
 Satyr Bard|humanoid|5.8|song of sleep; song of rage; wine|H h
 Lord of Revels|humanoid|6.2|wild song; endless feast; call the wood|H h
names Faun^, Reed Piper^, Satyr^, Satyr Dancer^, Satyr Reveler^, Satyr Ranger^, Grove Satyr^, Satyr Bard^, Wild Piper^, Satyr Prince^, Lord of Revels^, Piper at the World's Edge^
track Eye|brute tank|
 Cyclops|humanoid|11|one great eye; boulders; strength|H f
 Cyclops Smith|humanoid|13|hammer; living forge; armor|H f
 Cyclops King|humanoid|16|eye of thunder; quake; hammer|H f
names Cyclops^, Cyclops Shepherd^, Cyclops Brute^, Cyclops Smith^, Storm-Eye^, Cyclops Forgemaster^, Cyclops Warlord^, Titan-Smith^, Cyclops King^, Thunder-Eye^, Maker of Thunderbolts^
track Howl|swift brute|S
 Gnoll|humanoid|6|bite; laugh; pack hunter|H f
 Gnoll Packlord|humanoid|7|flail; frenzy; call the pack|H f
names Gnoll Scavenger^, Gnoll Hunter^, Gnoll^, Gnoll Raider^, Gnoll Bonepicker^, Gnoll Flailer^, Gnoll Frenzied^, Gnoll Packlord^, Gnoll Witch^, Gnoll Warlord^, Gnoll King^, The Last Laugh^
track Wrap|caster tank|S
 Mummy|humanoid|5.8|wrappings; curse; tireless|H f
 Tomb Priest|humanoid|6|sand magic; scarabs; curse|H f
 Pharaoh of Dust|humanoid|6.5|rule the tombs; sun disc; plague of sand|H f !wear the buried crown
names Wrapped One^, Mummy^, Mummy Guard^, Tomb Keeper^, Tomb Scribe^, Tomb Priest^, Scarab Priestess^, Tomb Prince^, Queen of the Sealed Tomb^, Pharaoh of Dust^, Undying Pharaoh^, The First Dynasty^
track Stone|tank stealth|S
 Gargoyle|winged-humanoid|5.5|stone skin; glide; still as stone|H f
 Gargoyle Sentinel|winged-humanoid|6.5|dive; stone claws; watch all night|H f
 Cathedral Lord|winged-humanoid|8|spire wings; bell voice; stone skin|H f
names Rain Spout^, Gargoyle^, Roof Lurker^, Gargoyle Watcher^, Gargoyle Sentinel^, Moss Gargoyle^, Marble Gargoyle^, Bell Gargoyle^, Obsidian Gargoyle^, Spire Lord^, Cathedral Lord^, Keeper of the Last Tower^
track Rime|brute tank|
 Yeti|humanoid|8|snow fur; strength; hurl ice|H f
 Yeti Chief|humanoid|10|blizzard roar; avalanche; strength|H f
names Yeti^, Snow Strider^, Cave Yeti^, Yeti Hunter^, Yeti Shaman^, Ice-Mane Yeti^, Yeti Chief^, Avalanche Yeti^, Blizzard Yeti^, Yeti King^, The Mountain's Shadow^
track Griffin|swift brute|S
 Griffin Chick|beast|2|peck; pounce; flutter|
 Griffin|beast|8|fly; talons; dive|a
 Royal Griffin|beast|12|storm dive; roar; carry a rider|a
names Griffin Chick, Griffin Fledgling, Young Griffin, Hippogriff, Griffin, Cliff Griffin, Snow Griffin, War Griffin, Golden Griffin, Royal Griffin, Storm Griffin, King of the Cliffs
track Unicorn|swift caster|S
 Unicorn Foal|beast|3|gallop; healing touch; shy|h
 Unicorn|beast|7.5|healing horn; holy light; gallop|a
 Winged Unicorn|beast|8.5|fly; starlight; heal a whole village|a !be forgiven
names Unicorn Foal, Young Unicorn, Unicorn, Moon Unicorn, Black Unicorn, Pegasus Foal, Pegasus, Storm Pegasus, Night Pegasus, Winged Unicorn, Star Unicorn, Last Unicorn of the Dawn
track Chimera|brute caster|S
 Manticore Cub|beast|4|sting; pounce; spines|
 Manticore|beast|9|tail of spines; venom; fly|f
 Chimera|beast|13|three heads; fire breath; venom bite|f
names Manticore Cub, Young Manticore, Manticore, Red Manticore, Desert Manticore, Lesser Chimera, Chimera, Ember Chimera, Frost Chimera, Plague Chimera, Elder Chimera, Mother of Chimeras
track Hound|swift brute|S
 Hell Pup|small-beast|3.4|bite; ember breath; bark twice|
 Two-Headed Hound|beast|5|two bites; ember breath; never sleeps|f
 Cerberus|beast|11|three heads; hellfire; guard the gate|f !guard a door for a year
names Hell Pup, Ember Hound, Hellhound, Hellhound Alpha, Two-Headed Hound, Ash Hound, Iron Hound, Gate Hound, Three-Headed Hound, Cerberus, Elder Cerberus, Warden of the Last Gate
track Riddle|caster tank|
 Sphinx|half-lion|9|riddles; wings; claws|H f
 Great Sphinx|half-lion|13|know all answers; sandstorm; stone gaze|H f
names Lesser Sphinx^, Sphinx^, Sphinx of the Road^, Sphinx Guardian^, Golden Sphinx^, Sphinx Oracle^, Black Sphinx^, Great Sphinx^, Sphinx of the Seven Riddles^, Sphinx Queen^, The Unanswered^
"""

# More old tales (the owner, Dec 24, on what Neverwinter Nights had: "Yep let's do it"): what was still missing. All our own designs.
FAMILIES['tales'] = """
depth 12
links Fang>Pelt, Pelt>Fang, Velvet>Legion, Legion>Velvet
track Fang|swift brute|S
 Werewolf|humanoid|6.5|change shape; claws; howl|H h
 Werewolf Packlord|humanoid|7.5|change shape; rend; call the pack|H f
 Moon-Crowned Werewolf|humanoid|8.5|change at will; blood moon; rend|H f !stay yourself through a full moon
names Newly Bitten^, Moon-Touched^, Werewolf^, Werewolf Prowler^, Red-Clawed Werewolf^, Werewolf Berserker^, Werewolf Packlord^, White Werewolf^, Werewolf Huntmaster^, Moon-Crowned Werewolf^, Werewolf King^, First of the Bitten^
track Pelt|swift stealth|S
 Wererat|humanoid|5.2|change shape; sneak; bite|H h
 Weretiger|humanoid|7|change shape; pounce; claws|H h
 Werebear|humanoid|9|change shape; strength; thick hide|H a
names Skin-Changer^, Wererat^, Werefox^, Werecat^, Wereraven^, Wereboar^, Werepanther^, Weretiger^, Werestag^, Werebear^, Great Werebear^, Wearer of Every Skin^
track Glimmer|swift caster|S
 Pixie|winged-humanoid|1.2|glimmer dust; flit; tricks|H h
 Fairy|winged-humanoid|2.5|sleep dust; vanish; tricks|H h
 Fairy Knight|winged-humanoid|4.5|needle lance; glamour; flit|H a
 Fairy Queen|winged-humanoid|5.6|summer court; glamour; wild magic|H a !keep a promise for a year and a day
names Dewdrop Pixie^, Pixie^, Pixie Trickster^, Thistle Pixie^, Fairy^, Snowdrop Fairy^, Fairy Knight^, Ember Fairy^, Fairy Duelist^, Winter Fairy Queen^, Summer Fairy Queen^, Queen of the Hidden Court^
track Velvet|caster stealth|S
 Succubus|winged-humanoid|5.7|charm; dream walk; drain strength|H h
 Nightmare Countess|winged-humanoid|6|dream walk; whip of shadow; charm|H f
 Queen of Dreams|winged-humanoid|6.4|endless sleep; dream court; drain strength|H f
names Whisper Imp^, Dream Thief^, Incubus^, Succubus^, Incubus Duelist^, Succubus Enchantress^, Incubus Knight^, Nightmare Countess^, Nightmare Duke^, Succubus Matriarch^, Lord of Sleepless Nights^, Queen of Dreams^
track Legion|brute caster|S
 Crow Demon|winged-humanoid|6.5|screech; dive; black feathers|H f
 Chain Demon|humanoid|7.5|living chains; drag; iron hide|H f
 Furnace Demon|winged-humanoid|11|heart of fire; burning blade; quake|H f
 Prince of Cinders|winged-humanoid|13|command the legion; burning blade; gate|H f
names Pit Runt^, Quill Demon^, Crow Demon^, Ram Demon^, Chain Demon^, Mantis Demon^, Boar Demon General^, Four-Armed Blademaster^, Furnace Demon^, Ash-Winged Tyrant^, Prince of Cinders^, The Tenth General^
track Twain|brute tank|
 Two-Headed Giant|humanoid|12|two clubs; never surprised; strength|H f
 Two-Headed Warchief|humanoid|15|two clubs; argue with itself; quake|H f
names Two-Headed Ogre^, Two-Headed Brute^, Two-Headed Giant^, Two-Headed Herder^, Two-Headed Shaman^, Two-Headed Frost Giant^, Two-Headed Warchief^, Two-Headed Fire Giant^, The Quarreling Kings^, Two-Headed Titan^, He Who Agrees With Himself^
track Web|caster swift|
 Webcursed Dark Elf|half-spider|8|webs; poison blade; walk on walls|H f
 Webcursed Priestess|half-spider|9|curse; webs; summon spiders|H f
names Webcursed Exile^, Webcursed Scout^, Webcursed Hunter^, Webcursed Blade^, Webcursed Mage^, Webcursed Priestess^, Webcursed Champion^, Webcursed Weaver^, Webcursed Oracle^, Webcursed Matriarch^, Bride of the Deep Web^
track Thought|caster stealth|
 Mind Thief|humanoid|6|steal a memory; mind lash; float|H f
 Thought-Eater|humanoid|6.8|devour thoughts; puppet; mind lash|H f
 Hollow Crown|humanoid|7.6|one mind, many bodies; silence; mind lash|H f
names Forgetful Thing^, Mind Thief^, Memory Collector^, Whispering Mask^, Thought-Eater^, Thread-Puller^, Dream Surgeon^, Mind Lord^, The Quiet Choir^, Hollow Crown^, That Which Thinks For You^
track Croak|brute caster|S
 Riot Toad|humanoid|6|leap; tongue lash; claws|H f
 Riot Toad Shaman|humanoid|7.5|chaos spells; croak of ruin; leap|H f
 Lord of Riot|humanoid|10|rain of toads; change the rules; croak of ruin|H f
names Riot Tadpole^, Green Riot Toad^, Riot Toad^, Blue Riot Toad^, Red Riot Toad^, Riot Toad Champion^, Riot Toad Shaman^, Gray Riot Toad^, Riot Toad Executioner^, Black Riot Toad^, Lord of Riot^, The Unruled^
track Delve|brute tank|
 Delver Grub|beast|3|dig; bite; hard shell|
 Tunnel Breaker|beast|10|dazzling eyes; break stone; great claws|f
 Mountain Eater|beast|16|break stone; quake; dazzling eyes|f
names Delver Grub, Young Delver, Delver, Tunnel Breaker, Glint-Eyed Breaker, Iron Breaker, Crystal Breaker, Magma Breaker, Obsidian Breaker, Mountain Eater, Hollower of the World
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

# Forms that had another name: they keep their id, which their models and pictures go by.
KEPT = {'Prism Maiden': 'glass-maiden', 'Ancient Amber': 'time-amber'}

# A form only ever becomes the same kind of creature (the owner, Dec 19: a wolf never turns into a bat; Dec 25: "Why would slime turn to
# glass or clockwork?"). Where a track holds two kinds, its names are parted here: each goes on only within its own.
PARTED = {
    ('crawlers', 'Hunter'): [['Young Mantis', 'Mantis', 'Mantis Blade', 'Blade Dancer Mantis']],
    ('insects', 'Blade'): [['Mantis Duelist', 'Mantis Swordmaster', 'Hundred-Strike Mantis']],
    ('spirits', 'Pack'): [['Fox Spirit', 'Ghost Fox']],
    ('insects', 'Swarm'): [['Firefly', 'Firefly Swarm']],
    ('sea', 'Reef'): [['Coral Polyp', 'Coral Guardian', 'Living Reef', 'Reef Colossus', 'Coral Titan', 'Coral Kingdom', 'Great Reef Spirit', 'Reef Mother', 'The Living Sea']],
    ('oddities', 'Dream'): [['Puzzle Box', 'Riddle Cube'], ['Scroll Swarm']],
    ('monster-folk', 'Bloodrite'): [['Underdark Priestess', 'Spider Priestess', 'Matriarch of the Dark', 'High Matriarch']],
}
# Where one of those kinds comes from and goes on to, and the few steps between families that are the same creature.
ALSO = """
Blade Bug > Young Mantis; Mantis > Mantis Duelist; Mantis Blade > Mantis Swordmaster; Blade Dancer Mantis > Hundred-Strike Mantis
Shrine Fox > Fox Spirit; Ghost Fox > Spirit Fox, Kitsune
Boulder Crab > Coral Polyp; Shark Pack > Ship Breaker
Living Book > Puzzle Box; Riddle Cube > Grimoire, Scroll Swarm; Hungry Tome > Scroll Swarm; Scroll Swarm > Forbidden Grimoire, Scroll Lord
Floating Eyeball > Forgetful Thing; Peeper > Mind Thief; Watcher Eye > Memory Collector; Gazer > Dream Surgeon; Dream Eater > Thread-Puller; Eye Sovereign > The Quiet Choir; Lord of Dreams > The Quiet Choir
Dark Elf Changeling > Webcursed Exile; Dark Elf Blademaster > Underdark Priestess; Dark Elf Mage > Underdark Priestess; High Matriarch > Dark Elf Archmage, Webcursed Matriarch
Shadow Dancer > Spider Priestess; Webcursed Mage > Webcursed Priestess, Underdark Priestess
Orc Whelp > Two-Headed Ogre; Ogre > Two-Headed Brute, Cyclops Shepherd; Ogre Chief > Two-Headed Herder, Hill Giant
Cave Crawler > Hundred-Step Maiden; Bone Centipede > Venom Dancer; Ossuary Crawler > Iron Coil Lancer; Deep Crawler > Venom Sorceress; Stone Eater > Coil Warlord; Earth Wyrm Centipede > Empress of a Hundred Legs; Continent Coil > World Root Goddess
Beetle > Delver Grub, Firefly; Firefly > Rhino Beetle; Firefly Swarm > Stag Beetle; Grub > Gnat Cloud; Larva > Dragonfly; Wyrmling > River Drake; Jellyfish > Sea Sprite
"""
# Lines that begin partway up, where one kind of creature takes a person's shape (every beast's line should lead to a humanoid; the owner, Dec 25).
# name: stage | body | feet long | skills
BRANCHES = {('crawlers', 'Hundred', ('swift', 'caster'), 'feared'): """
Hundred-Step Maiden|8|half-centipede|14|paralyze bite; coil; a hundred steps
Venom Dancer|9|half-centipede|15|poison dance; coil; paralyze
Iron Coil Lancer|10|half-centipede|16.5|lance charge; plate armor; coil
Venom Sorceress|11|half-centipede|17|venom magic; curse; crystal spit
Coil Warlord|12|half-centipede|19|command crawlers; crush coil; war cry
Empress of a Hundred Legs|13|half-centipede|20|rule the crawlers; venom rain; silk binding
World Root Goddess|16|half-centipede|22|wake the forest; root the ground; bloom
"""}
# Kinds that nothing else turns into: they can be begun as.
BEGUN = ['Cyclops', 'Yeti', 'Lesser Sphinx', 'Animated Dagger', 'Reef Fish', 'Hobgoblin', 'Ogre']
# Those that go on two legs and have hands, whatever their body's called.
HUMANOID = {('constructs', 'Golem'), ('constructs', 'Steel')}
HUMANOID_NAMES = {'Mushroom Folk', 'Spore Walker', 'Fungal Knight', 'Fungal Lord', 'Spore King'}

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

for (fam, track, roles, towns), text in BRANCHES.items():
    for name, stage, body, size, skills in (l.split('|') for l in text.strip().splitlines()):
        forms.append(dict(id=slug(name), name=name, family=fam, track=track, stage=int(stage), start=False, human_form=True, body=body, size_ft=float(size), roles=list(roles),
                          skills=[s.strip() for s in skills.split(';')], towns=towns, needs='', evolves_to=[]))

by_name = {f['name']: f for f in forms}
for f in forms:
    if f['name'] in KEPT:
        f['id'] = KEPT[f['name']]
    if f['name'] in BEGUN:
        f['start'] = True
by_id = {f['id']: f for f in forms}


def part_of(f):
    """Which kind within its track a form is (0 when the track is all one)."""
    for k, names in enumerate(PARTED.get((f['family'], f['track']), [])):
        if f['name'] in names:
            return k + 1
    return 0


lines = {}
for f in forms:
    lines.setdefault((f['family'], f['track'], part_of(f)), []).append(f)
for l in lines.values():
    l.sort(key=lambda f: f['stage'])
also = {}
for part in re.split(r'[;\n]', ALSO):
    if part.strip():
        a, b = part.split(' > ')
        also.setdefault(a.strip(), []).extend(n.strip() for n in b.split(','))
for a, bs in also.items():
    for n in [a] + bs:
        assert n in by_name, 'ALSO names %s: no such form' % n
# wiring: on along its own line; to its near kin (`links`); and what `ALSO` adds. With only one way on, there's the one after it too, for
# whoever waits: every evolution is a choice of 2 or 3, till the end of the line.
for (fam, track, part), l in lines.items():
    for i, f in enumerate(l):
        opts = l[i + 1:i + 2] + [by_name[n] for n in also.get(f['name'], [])]
        near = []
        for t in LINKS[fam].get(track, []):
            near += [g for (a, b, p), m in lines.items() if a == fam and b == t and p == 0 for g in m if g['stage'] == f['stage'] + 1]
        # (never back out of a person's shape by crossing)
        near = [g for g in near if g['human_form'] or not f['human_form']]
        if near:
            k = f['stage'] % len(near)
            near = near[k:] + near[:k]
        for g in near + l[i + 2:i + 3]:
            if len(opts) < (3 if g in near and f['stage'] % 2 else 2) and g not in opts:
                opts.append(g)
        f['evolves_to'] = [dict(to=g['id'], level=level_of(g['stage']), needs=g['needs']) for g in opts[:3]]

# every form can be come to: one nobody evolves into is offered by its near kin of the stage before
for f in forms:
    if f['start'] or any(e['to'] == f['id'] for g in forms for e in g['evolves_to']):
        continue
    prev = [g for g in forms if g['family'] == f['family'] and g['stage'] == f['stage'] - 1 and f['track'] in LINKS[f['family']].get(g['track'], []) and len(g['evolves_to']) < 4]
    assert prev, 'nothing becomes %s' % f['name']
    to = prev[0]['evolves_to']
    if len(to) > 2:
        # (in place of one that can be come to some other way, never its own line's next)
        spare = [e for e in to[1:] if by_id[e['to']]['start'] or sum(e['to'] == q['to'] for g in forms for q in g['evolves_to']) > 1]
        to.remove(spare[-1])
    to.append(dict(to=f['id'], level=level_of(f['stage']), needs=f['needs']))

# a humanoid: a person's face, or a body on two legs with hands (goblins, skeletons, giants)
for f in forms:
    f['humanoid'] = f['human_form'] or 'humanoid' in f['body'] or f['body'].startswith('half') or f['body'] in ('skeleton', 'giant') or (f['family'], f['track']) in HUMANOID or f['name'] in HUMANOID_NAMES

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
