"""Writes Neverdeep's monster list (data/monsters.json): every form you can start as or evolve into."""
import json, sys

F = []  # forms
def form(id, name, family, stage, body, size_ft, skills, into=(), start=False, human=False, towns='hunted', weak=''):
    F.append(dict(id=id, name=name, family=family, stage=stage, start=start, human_form=human, body=body,
                  size_ft=size_ft, skills=list(skills), weak_to=weak, towns=towns,
                  evolves_to=[dict(to=t, level=lv, needs=n) for t, lv, n in into]))

L1, L2, L3 = 15, 35, 60  # evolution levels: first, second, last

# --- Ooze
for sid, nm, sk, wk in [('slime', 'Slime', ['absorb', 'squeeze through gaps', 'split'], 'fire'),
                        ('acid-slime', 'Acid Slime', ['absorb', 'acid touch', 'melt armor'], 'cold'),
                        ('metal-slime', 'Metal Slime', ['absorb', 'hard shell', 'flee fast'], 'lightning'),
                        ('shadow-ooze', 'Shadow Ooze', ['absorb', 'hide in shadow', 'drain'], 'light')]:
    form(sid, nm, 'ooze', 1, 'blob', 1, sk, [('great-slime', L1, '')], start=True, weak=wk)
form('great-slime', 'Great Slime', 'ooze', 2, 'blob', 4, ['absorb', 'copy a skill', 'engulf'], [('demon-slime', L2, 'absorb 20 kinds of monster'), ('slime-lord', L2, 'copy a human form')])
form('demon-slime', 'Demon Slime', 'ooze', 3, 'blob', 9, ['absorb', 'copy any skill', 'devour'], weak='holy')
form('slime-lord', 'Slime Lord', 'ooze', 3, 'humanoid', 5.5, ['shape-shift', 'copy a skill', 'absorb'], human=True, towns='hidden')

# --- Crawlers
for sid, nm, mid, sk in [('spider', 'Spider', 'weaver-spider', ['webs', 'poison bite', 'climb walls']),
                         ('scorpion', 'Scorpion', 'deathstalker', ['stinger', 'burrow', 'hard plates']),
                         ('centipede', 'Centipede', 'giant-centipede', ['many legs', 'paralyze bite', 'coil']),
                         ('ant', 'Ant', 'ant-soldier', ['carry ten times its weight', 'call the colony', 'acid spray'])]:
    form(sid, nm, 'crawlers', 1, 'crawler', 1, sk, [(mid, L1, '')], start=True, weak='fire')
form('weaver-spider', 'Weaver Spider', 'crawlers', 2, 'crawler', 5, ['webs', 'poison', 'threads that cut'], [('arachne', L2, ''), ('spider-queen', L3, 'lead a nest')])
form('deathstalker', 'Deathstalker', 'crawlers', 2, 'crawler', 6, ['stinger', 'burrow', 'sand cloak'], [('scorpion-knight', L2, '')])
form('giant-centipede', 'Giant Centipede', 'crawlers', 2, 'serpent', 14, ['coil', 'paralyze', 'tunnel'], [('arachne', L2, 'eat a spider queen')])
form('ant-soldier', 'Ant Soldier', 'crawlers', 2, 'crawler', 4, ['call the colony', 'acid', 'dig'], [('ant-queen', L2, 'found a colony')])
form('arachne', 'Arachne', 'crawlers', 3, 'half-spider', 8, ['webs', 'poison', 'thread magic'], human=True, towns='feared')
form('spider-queen', 'Spider Queen', 'crawlers', 4, 'crawler', 20, ['brood', 'webs', 'mind threads'])
form('scorpion-knight', 'Scorpion Knight', 'crawlers', 3, 'half-scorpion', 8, ['stinger lance', 'armor plates', 'burrow'], human=True, towns='feared')
form('ant-queen', 'Ant Queen', 'crawlers', 3, 'humanoid', 6, ['command the colony', 'build', 'acid'], human=True, towns='feared')

# --- Undead
for sid, nm, sk in [('skeleton', 'Skeleton', ['wear any armor', 'rebuild from bones', 'no breath']),
                    ('zombie', 'Zombie', ['hard to kill', 'infecting bite', 'strength']),
                    ('ghoul', 'Ghoul', ['eat to heal', 'paralyze claws', 'see in the dark']),
                    ('bone-rat', 'Bone Rat', ['tiny', 'gnaw', 'swarm'])]:
    form(sid, nm, 'undead', 1, 'skeleton' if sid != 'bone-rat' else 'small-beast', 6 if sid != 'bone-rat' else 1, sk,
         [('skeleton-knight', L1, ''), ('ghoul-lord', L1, 'eat 50 foes')] if sid != 'bone-rat' else [('skeleton-knight', L1, 'gather a full skeleton')], start=True, weak='holy')
form('vampire-spawn', 'Vampire Spawn', 'undead', 1, 'humanoid', 5.5, ['drink blood', 'mist step', 'charm'], [('vampire', L1, '')], start=True, human=True, towns='hidden', weak='sunlight')
form('skeleton-knight', 'Skeleton Knight', 'undead', 2, 'skeleton', 6.5, ['armor', 'death charge', 'raise bones'], [('lich', L2, 'learn dark magic'), ('death-knight', L2, 'win 100 duels')], weak='holy')
form('ghoul-lord', 'Ghoul Lord', 'undead', 2, 'humanoid', 7, ['devour', 'pack of ghouls', 'rot'], [('lich', L2, 'learn dark magic')], weak='holy')
form('lich', 'Lich', 'undead', 3, 'skeleton', 6.5, ['dark magic', 'phylactery', 'raise the dead'], [('elder-lich', L3, '')], weak='holy')
form('elder-lich', 'Elder Lich', 'undead', 4, 'skeleton', 7, ['the highest magic', 'aura of death', 'command undead'], human=True, towns='hidden')
form('death-knight', 'Death Knight', 'undead', 3, 'skeleton', 7.5, ['death blade', 'undead steed', 'fear'], weak='holy')
form('vampire', 'Vampire', 'undead', 2, 'humanoid', 6, ['blood magic', 'bats', 'charm'], [('true-ancestor', L2, '')], human=True, towns='hidden', weak='sunlight')
form('true-ancestor', 'True Ancestor', 'undead', 3, 'humanoid', 6, ['blood magic', 'walk in sunlight', 'command vampires'], human=True, towns='hidden')

# --- Spirits
for sid, nm, sk in [('wisp', 'Wisp', ['light', 'float', 'lure']),
                    ('ghost', 'Ghost', ['pass through walls', 'possess', 'chill touch']),
                    ('poltergeist', 'Poltergeist', ['throw things', 'invisible', 'scare'])]:
    form(sid, nm, 'spirits', 1, 'spirit', 3, sk, [('wraith', L1, ''), ('banshee', L1, 'scream 100 times')], start=True, weak='holy')
form('wraith', 'Wraith', 'spirits', 2, 'spirit', 7, ['drain life', 'shadow step', 'possess'], [('fallen-angel', L2, 'forgive or betray a god'), ('demon', L2, 'make a pact'), ('spirit-lord', L2, 'bind 10 spirits')])
form('banshee', 'Banshee', 'spirits', 2, 'spirit', 6, ['death wail', 'float', 'foresee death'], [('spirit-lord', L2, 'bind 10 spirits'), ('demon', L2, 'make a pact')])
form('fallen-angel', 'Fallen Angel', 'spirits', 3, 'winged-humanoid', 6, ['black feathered wings', 'dark light', 'flight'], human=True, towns='feared')
form('demon', 'Demon', 'spirits', 3, 'winged-humanoid', 7, ['horns and wings', 'hellfire', 'contracts'], human=True, towns='hunted')
form('spirit-lord', 'Spirit Lord', 'spirits', 3, 'humanoid', 6, ['command spirits', 'possess', 'float'], human=True, towns='hidden')

# --- Goblin-kin
for sid, nm, sk, to in [('goblin', 'Goblin', ['tribe', 'traps', 'scavenge'], 'hobgoblin'),
                        ('kobold', 'Kobold', ['dig', 'traps', 'sense gold'], 'kobold-chief'),
                        ('imp', 'Imp', ['small fire', 'fly', 'mischief'], 'lesser-demon')]:
    form(sid, nm, 'goblin-kin', 1, 'small-humanoid', 3, sk, [(to, L1, '')], start=True)
form('hobgoblin', 'Hobgoblin', 'goblin-kin', 2, 'humanoid', 6, ['tribe', 'weapons', 'war cry'], [('goblin-lord', L2, 'lead 20 goblins')])
form('kobold-chief', 'Kobold Chief', 'goblin-kin', 2, 'humanoid', 4.5, ['mines', 'traps', 'tribe'], [('goblin-lord', L2, 'lead 20 kobolds'), ('dragonewt', L2, 'serve a dragon')])
form('lesser-demon', 'Lesser Demon', 'goblin-kin', 2, 'winged-humanoid', 5, ['fire', 'fly', 'contracts'], [('archdemon', L2, 'collect 10 contracts')])
form('goblin-lord', 'Goblin Lord', 'goblin-kin', 3, 'humanoid', 7, ['command', 'build a village', 'war'], [('oni', L3, '')])
form('oni', 'Oni', 'goblin-kin', 4, 'humanoid', 7.5, ['horns', 'great strength', 'thunder'], human=True, towns='feared')
form('archdemon', 'Archdemon', 'goblin-kin', 3, 'winged-humanoid', 8, ['hellfire', 'command demons', 'contracts'], human=True, towns='hunted')

# --- Beasts
beasts = [('wolf-pup', 'Wolf Pup', 'dire-wolf', ['bite', 'smell', 'pack']), ('fox-kit', 'Fox Kit', 'kitsune', ['illusions', 'fox fire', 'quick']),
          ('horned-rabbit', 'Horned Rabbit', 'al-miraj', ['charge', 'jump', 'hide']), ('bat', 'Bat', 'giant-bat', ['fly', 'echo sense', 'drink blood']),
          ('rat', 'Rat', 'rat-king', ['swarm', 'plague bite', 'gnaw'])]
for sid, nm, to, sk in beasts:
    form(sid, nm, 'beasts', 1, 'small-beast', 1.5, sk, [(to, L1, '')], start=True)
form('dire-wolf', 'Dire Wolf', 'beasts', 2, 'beast', 5, ['pack', 'howl', 'fast'], [('fenrir', L2, ''), ('wolfkin', L2, 'befriend a human')])
form('kitsune', 'Kitsune', 'beasts', 2, 'beast', 4, ['illusions', 'fox fire', 'gains tails'], [('nine-tails', L2, 'grow nine tails')])
form('al-miraj', 'Al-miraj', 'beasts', 2, 'beast', 3, ['horn charge', 'leap', 'luck'], [('wolfkin', L2, 'befriend a human')])
form('giant-bat', 'Giant Bat', 'beasts', 2, 'flyer', 6, ['fly', 'echo sense', 'blood'], [('vampire-bat-lord', L2, '')])
form('rat-king', 'Rat King', 'beasts', 2, 'beast', 3, ['command rats', 'plague', 'gnaw'], [('wolfkin', L2, 'befriend a human')])
form('fenrir', 'Fenrir', 'beasts', 3, 'beast', 14, ['devour', 'frost howl', 'storm run'])
form('nine-tails', 'Nine-Tails', 'beasts', 3, 'humanoid', 5.5, ['nine tails', 'illusions', 'fox fire'], human=True, towns='hidden')
form('wolfkin', 'Wolfkin', 'beasts', 3, 'humanoid', 6, ['ears and tail', 'smell', 'pack'], human=True, towns='accepted')
form('vampire-bat-lord', 'Vampire Bat Lord', 'beasts', 3, 'winged-humanoid', 6, ['bat wings', 'blood', 'swarm of bats'], human=True, towns='feared')

# --- Reptiles
for sid, nm, to, sk in [('lizard', 'Lizard', 'drake', ['climb', 'tail drop', 'scales']), ('wyrmling', 'Wyrmling', 'drake', ['tiny breath', 'scales', 'hoard sense']),
                        ('snake', 'Snake', 'lamia', ['venom', 'coil', 'heat sight']), ('salamander', 'Salamander', 'fire-salamander', ['fire skin', 'swim', 'regrow'])]:
    form(sid, nm, 'reptiles', 1, 'reptile' if sid != 'snake' else 'serpent', 2, sk, [(to, L1, '')] + ([('basilisk', L1, 'look a foe in the eye')] if sid == 'snake' else []), start=True, weak='cold')
form('drake', 'Drake', 'reptiles', 2, 'reptile', 10, ['breath', 'scales', 'charge'], [('wyvern', L2, '')], weak='cold')
form('lamia', 'Lamia', 'reptiles', 2, 'half-serpent', 12, ['coil', 'charm', 'venom'], [('naga', L2, '')], human=True, towns='feared')
form('basilisk', 'Basilisk', 'reptiles', 2, 'reptile', 12, ['stone gaze', 'venom', 'scales'], [('naga', L2, '')])
form('fire-salamander', 'Fire Salamander', 'reptiles', 2, 'reptile', 6, ['fire', 'lava swim', 'regrow'], [('wyvern', L2, 'grow wings in a volcano')])
form('wyvern', 'Wyvern', 'reptiles', 3, 'dragon', 25, ['flight', 'poison tail', 'breath'], [('dragon', L3, ''), ('dragonkin', L3, 'take a human form')])
form('dragon', 'Dragon', 'reptiles', 4, 'dragon', 60, ['great breath', 'flight', 'dragon magic'])
form('dragonkin', 'Dragonkin', 'reptiles', 4, 'winged-humanoid', 6.5, ['wings and horns', 'breath', 'scales'], human=True, towns='feared')
form('naga', 'Naga', 'reptiles', 3, 'half-serpent', 15, ['water magic', 'coil', 'venom'], human=True, towns='feared')

# --- Plants and fungi
for sid, nm, to, sk in [('sapling', 'Sapling', 'treant', ['root', 'photosynthesis', 'bark skin']), ('mandrake', 'Mandrake', 'alraune', ['scream', 'potion root', 'hide in soil']),
                        ('mushroom-folk', 'Mushroom Folk', 'fungal-lord', ['spores', 'sleep cloud', 'grow back']), ('thorn-vine', 'Thorn Vine', 'alraune', ['thorns', 'grab', 'climb'])]:
    form(sid, nm, 'plants', 1, 'plant', 2, sk, [(to, L1, '')], start=True, weak='fire')
form('treant', 'Treant', 'plants', 2, 'plant', 15, ['great strength', 'roots', 'forest talk'], [('elder-treant', L2, ''), ('dryad', L2, 'tend a sacred tree')], weak='fire')
form('alraune', 'Alraune', 'plants', 2, 'flower-humanoid', 6, ['charm scent', 'vines', 'poison pollen'], [('dryad', L2, '')], human=True, towns='feared', weak='fire')
form('fungal-lord', 'Fungal Lord', 'plants', 2, 'plant', 8, ['spore army', 'mind spores', 'rot'], [('elder-treant', L2, 'take a forest')], weak='fire')
form('dryad', 'Dryad', 'plants', 3, 'humanoid', 5.5, ['nature magic', 'tree step', 'heal'], human=True, towns='accepted', weak='fire')
form('elder-treant', 'Elder Treant', 'plants', 3, 'plant', 40, ['forest command', 'earthquake roots', 'ancient'], weak='fire')

# --- Constructs
for sid, nm, to, sk in [('mimic', 'Mimic', 'greater-mimic', ['disguise as a chest', 'ambush', 'eat loot']), ('living-armor', 'Living Armor', 'dullahan', ['armor body', 'no breath', 'parry']),
                        ('clay-golem', 'Clay Golem', 'iron-golem', ['reshape', 'heavy', 'mend with clay']), ('doll', 'Doll', 'automaton', ['strings', 'tiny', 'mimic voices'])]:
    form(sid, nm, 'constructs', 1, 'construct', 2 if sid in ('mimic', 'doll') else 6, sk, [(to, L1, '')], start=True, weak='lightning')
form('greater-mimic', 'Greater Mimic', 'constructs', 2, 'construct', 6, ['disguise as anything', 'swallow', 'loot magic'], [('treasure-lord', L2, 'eat 1000 items')])
form('treasure-lord', 'Treasure Lord', 'constructs', 3, 'humanoid', 6, ['wear its hoard', 'gold magic', 'disguise'], human=True, towns='hidden')
form('dullahan', 'Dullahan', 'constructs', 2, 'humanoid', 7, ['headless', 'death steed', 'cursed blade'], [('automaton', L2, 'find a heart')], towns='feared')
form('iron-golem', 'Iron Golem', 'constructs', 2, 'construct', 12, ['iron body', 'smash', 'immune to magic'], [('automaton', L2, 'find a heart')], weak='lightning')
form('automaton', 'Automaton', 'constructs', 3, 'humanoid', 5.5, ['clockwork', 'tools in its arms', 'never tires'], human=True, towns='accepted')

# --- Elementals
for sid, nm, mid, top, el in [('ember', 'Ember', 'fire-elemental', 'ifrit', 'fire'), ('droplet', 'Droplet', 'water-elemental', 'undine', 'water'),
                              ('pebble', 'Pebble', 'earth-elemental', 'titan', 'earth'), ('gust', 'Gust', 'wind-elemental', 'sylph', 'wind')]:
    opp = dict(fire='water', water='lightning', earth='wind', wind='earth')[el]
    form(sid, nm, 'elementals', 1, 'elemental', 1, [el + ' body', el + ' bolt', 'merge with ' + el], [(mid, L1, '')], start=True, weak=opp)
    form(mid, nm.replace(nm, el.title()) + ' Elemental', 'elementals', 2, 'elemental', 8, [el + ' body', el + ' storm', 'reform'], [(top, L2, '')], weak=opp)
    form(top, {'ifrit': 'Ifrit', 'undine': 'Undine', 'titan': 'Titan', 'sylph': 'Sylph'}[top], 'elementals', 3, 'humanoid' if top != 'titan' else 'giant',
         6 if top != 'titan' else 30, [el + ' mastery', 'grant wishes' if top == 'ifrit' else el + ' form', el + ' armor'], human=top != 'titan', towns='feared', weak=opp)

# --- Sea and swamp
for sid, nm, to, sk in [('tadpole', 'Tadpole', 'frogman', ['swim', 'grow fast', 'slime skin']), ('crab', 'Crab', 'giant-crab', ['pincers', 'shell', 'sideways dash']),
                        ('eel', 'Eel', 'sea-serpent', ['shock', 'swim', 'slip free']), ('jellyfish', 'Jellyfish', 'kraken-spawn', ['sting', 'glow', 'float'])]:
    form(sid, nm, 'sea', 1, 'aquatic', 1, sk, [(to, L1, '')], start=True, weak='lightning' if sid != 'eel' else 'earth')
form('frogman', 'Frogman', 'sea', 2, 'humanoid', 5, ['leap', 'tongue', 'swim'], [('mermaid', L2, 'find the sea')], towns='feared')
form('giant-crab', 'Giant Crab', 'sea', 2, 'crawler', 10, ['crush', 'shell', 'bubble shield'], [('leviathan', L3, '')])
form('sea-serpent', 'Sea Serpent', 'sea', 2, 'serpent', 40, ['storm', 'coil ships', 'shock'], [('leviathan', L2, '')])
form('kraken-spawn', 'Kraken Spawn', 'sea', 2, 'aquatic', 12, ['tentacles', 'ink', 'pull under'], [('kraken', L2, ''), ('mermaid', L2, 'save a sailor')])
form('mermaid', 'Mermaid', 'sea', 3, 'half-fish', 6, ['song', 'water magic', 'legs on land'], human=True, towns='hidden')
form('kraken', 'Kraken', 'sea', 3, 'aquatic', 100, ['sink ships', 'tentacles', 'deep call'])
form('leviathan', 'Leviathan', 'sea', 4, 'serpent', 300, ['tidal wave', 'swallow', 'sea lord'])

# --- Insects
for sid, nm, to, sk in [('larva', 'Larva', 'giant-moth', ['eat leaves', 'silk', 'cocoon']), ('moth', 'Moth', 'giant-moth', ['fly', 'dust scales', 'night sight']),
                        ('beetle', 'Beetle', 'rhino-beetle', ['hard shell', 'push', 'dig']), ('bee', 'Bee', 'hornet', ['sting', 'fly', 'hive call'])]:
    form(sid, nm, 'insects', 1, 'insect', 1, sk, [(to, L1, '')], start=True, weak='fire')
form('giant-moth', 'Giant Moth', 'insects', 2, 'flyer', 8, ['sleep dust', 'fly', 'light lure'], [('mothkin', L2, '')], weak='fire')
form('rhino-beetle', 'Rhino Beetle', 'insects', 2, 'insect', 6, ['horn charge', 'shell', 'lift'], [('beetle-knight', L2, '')], weak='fire')
form('hornet', 'Hornet', 'insects', 2, 'flyer', 4, ['stinger', 'swarm', 'fly'], [('hive-queen', L2, 'found a hive')], weak='fire')
form('mothkin', 'Mothkin', 'insects', 3, 'winged-humanoid', 5.5, ['moth wings', 'dust magic', 'antennae'], human=True, towns='feared')
form('beetle-knight', 'Beetle Knight', 'insects', 3, 'humanoid', 7, ['shell armor', 'horn lance', 'lift'], human=True, towns='feared')
form('hive-queen', 'Hive Queen', 'insects', 3, 'winged-humanoid', 6, ['command the hive', 'royal jelly', 'sting'], human=True, towns='feared')

# --- Oddities
for sid, nm, to, sk in [('floating-eyeball', 'Floating Eyeball', 'evil-eye', ['gaze', 'float', 'see far']), ('living-book', 'Living Book', 'grimoire', ['spells', 'paper cuts', 'read minds']),
                        ('shadow', 'Shadow', 'shade', ['hide', 'stretch', 'steal shadows'])]:
    form(sid, nm, 'oddities', 1, 'oddity', 1, sk, [(to, L1, '')], start=True, weak='light' if sid == 'shadow' else 'fire')
form('evil-eye', 'Evil Eye', 'oddities', 2, 'oddity', 4, ['curse gaze', 'float', 'many eyes'], [('all-seeing-eye', L2, '')])
form('grimoire', 'Grimoire', 'oddities', 2, 'oddity', 2, ['many spells', 'summon', 'bind'], [('archive-lord', L2, 'read 100 books')])
form('shade', 'Shade', 'oddities', 2, 'spirit', 6, ['shadow step', 'drain', 'copy shapes'], [('shadow-sovereign', L2, '')], weak='light')
form('all-seeing-eye', 'All-Seeing Eye', 'oddities', 3, 'oddity', 8, ['ten eye beams', 'anti-magic gaze', 'float'])
form('archive-lord', 'Archive Lord', 'oddities', 3, 'humanoid', 6, ['all known spells', 'paper wings', 'bind'], human=True, towns='hidden')
form('shadow-sovereign', 'Shadow Sovereign', 'oddities', 3, 'humanoid', 6, ['shadow army', 'shadow step', 'eclipse'], human=True, towns='hidden', weak='light')

# --- Monster folk (start closer to human)
for sid, nm, to, sk in [('orc-whelp', 'Orc Whelp', 'orc-warlord', ['strength', 'rage', 'tough']), ('lizardman-hatchling', 'Lizardman Hatchling', 'dragonewt', ['swim', 'scales', 'spear']),
                        ('harpy-chick', 'Harpy Chick', 'harpy-queen', ['fly', 'talons', 'song']), ('dark-elf-changeling', 'Dark Elf Changeling', 'dark-elf', ['magic', 'night sight', 'stealth'])]:
    form(sid, nm, 'monster-folk', 1, 'small-humanoid', 3.5, sk, [(to, L1, '')], start=True, towns='feared')
form('orc-warlord', 'Orc Warlord', 'monster-folk', 2, 'humanoid', 7, ['warband', 'rage', 'great axe'], human=True, towns='feared')
form('dragonewt', 'Dragonewt', 'monster-folk', 3, 'humanoid', 6.5, ['scales', 'small wings', 'breath'], human=True, towns='feared')
form('harpy-queen', 'Harpy Queen', 'monster-folk', 2, 'winged-humanoid', 5.5, ['feathered arms', 'song', 'dive'], human=True, towns='feared')
form('dark-elf', 'Dark Elf', 'monster-folk', 2, 'humanoid', 5.5, ['dark magic', 'stealth', 'long life'], human=True, towns='accepted')

ids = [f['id'] for f in F]
assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
fams = ['ooze', 'crawlers', 'undead', 'spirits', 'goblin-kin', 'beasts', 'reptiles', 'plants', 'constructs', 'elementals', 'sea', 'insects', 'oddities', 'monster-folk']
out = {'about': 'Neverdeep: every monster you can start as (start: true) or evolve into. Sizes in feet. Levels are when an evolution opens; needs is an extra deed (empty: none). towns: how towns take it (accepted, hidden: passes if disguised, feared, hunted).',
       'families': fams, 'forms': F}
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print(len(F), 'forms,', sum(f['start'] for f in F), 'starts')
