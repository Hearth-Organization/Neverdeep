#!/usr/bin/env python3
"""People worth meeting: our own characters, each a wink at a story somebody loves (their names, looks and words are ours).
Run again after a change: it writes `known` and their views into data/world/regions/*.json. `by` is a hidden thing
(make_eggs.py), a lair (make_lairs.py) or `market`; `off` is feet from it."""
import json, sys

from make_eggs import LAND as EGGS
from make_lairs import LAND as LAIRS, ROOT, written

def p(name, trade, by, off, says, people="human", man=False, old=False, role="folk", cloak=False, tall=0.0, turn=0, **colors):
    return dict(name=name, trade=trade, by=by, off=list(off), turn=turn, says=says, people=people, man=man, old=old, role=role, cloak=cloak, tall=tall, colors=colors)

LAND = {
"valdmere-varenhold": [
    p("Tam Barrow", "out shopping", "market", (-10, -7), ["One hit. It's always just the one hit. And now the turnip sale's over.", "Dragon? Oh, the dragon. Yes, it's behind the mill. Most of it."], man=True, cloak=True, cloth="#d8b430", second="#b03a30", hair="#2a2420"),
    p("Gray Harl", "goblin work only", "market", (12, -8), ["Dragon? No. Demon lord? No. Is there a goblin in it?", "They dig a second way out. Always look for the second way out."], man=True, role="guard", cloth="#6a7078", second="#4a4038"),
    p("Marta Stone", "innkeeper", "market", (30, -7), ["House rule: nobody arm-wrestles me twice.", "The last fellow's hand is fine. He writes with the other one."], tall=1.08, cloth="#8a3a2c", second="#e0d4bc", hair="#a4522c"),
    p("Pell Loudly", "tells what happens next", "market", (-28, -8), ["Next time: a stranger comes to town! Do they buy bread? Don't miss it!", "Last time you walked over here. It was a slow one. We used some of it twice."], man=True, cloak=True, cloth="#5a3a8a", second="#e0b040", hair="#d8a040"),
    p("Ged of the Three Posts", "training", "the Three Posts", (1, -9), ["Nine thousand, nine hundred and... what? Now I've got to start again.", "The weights? I take them off for special occasions."], man=True, cloth="#d86a28", second="#2c3a6a", hair="#1c1a20"),
    p("Kelda Fairpaw", "minds the owls", "the Owl Post", (4, -6), ["There's one letter here nobody's come for. Eleven years late. Says something about a school.", "The white owl's called Biscuit. The brown one won't say."], hair="#c8b48c", cloth="#4a6a5a"),
],
"valdmere-silvermere": [
    p("Dame Brisa Holt", "knight of the front line", "market", (-9, -8), ["Stand behind me! No, further. I want all of it to hit me.", "Eleven arrows yesterday. It was a wonderful day."], role="guard", tall=1.05, cloth="#c8a040", second="#7a2c3a", hair="#e0c070"),
    p("Pipra Quench", "mage of the one spell", "market", (-4, -9), ["I know one spell. You may use it once a day. Stand well back. Further. No, the next county.", "After it I have to be carried. Somebody has to carry me."], cloak=True, cloth="#8a2430", second="#2c2430", hair="#3a2420", eyes="#d83a30"),
    p("Cobb Lucklow", "treasure hunter", "market", (2, -8), ["Fourteen chests this month. Eleven of them bit me.", "We share a room above the stable. The horse complains about us."], man=True, cloth="#3a7a4a", second="#8a5a30", hair="#6a4428"),
    p("Bren Oxley", "carter", "the Upended Cart", (-9, -5), ["Not again. Please, not again.", "It's the same cart. It's always the same cart."], man=True, old=True, cloth="#6a7a3a"),
    p("Jory Ladle", "noodle cook", "the Late Cart", (0, 5), ["Eat it quickly and you'll feel like you could walk all night.", "Thirteen bowls. One customer. She paid in river stones."], man=True, turn=0, cloth="#e8e0d0", second="#b03a30"),
],
"valdmere-port-meridia": [
    p("Alder Fennick", "a perfectly ordinary husband", "market", (-3, -8), ["We're a perfectly ordinary family. Why? Who's asking?", "I'm a doctor for the mind. That is my job. That is my only job."], man=True, tall=1.06, cloth="#3a5a4a", second="#c8c0b0", hair="#d8c078"),
    p("Rosa Fennick", "a perfectly ordinary wife", "market", (0, -8), ["Perfectly ordinary. Would you like some soup? He's never finished it.", "Oh, that? A letter opener. A long one."], cloth="#a82c3a", second="#2a2428", hair="#241e26", eyes="#b8303a"),
    p("Old Wen Harrow", "harbor master", "the Hat on the Post", (4, -4), ["Touch the hat and you'll swim home. He said he'd come back for it.", "Nineteen years it's hung there. I oil the nail."], man=True, old=True, cloth="#2c4a6a", second="#c8b890"),
    p("Tully Marsh", "noodle cook", "the Harbor Noodles", (0, 5), ["Extra broth for anybody who's been chased today.", "The secret's in the pot. I've never washed the pot."], cloth="#d8d0c0", second="#2c5a7a", hair="#b85a30"),
    p("Ness Copperlid", "keeps the humming box", "the Humming Box", (5, -5), ["It hums louder when you say thank you. Go on.", "One copper, one bottle. It fell out of the sky and it's never once been rude."], hair="#7a9ac0", cloth="#c87a3a"),
],
"elunwyr-sylvarith": [
    p("Ysel Fernwhile", "collector of small spells", "the Crossed Signs", (-7, -4), ["This one turns sweet grapes sour. It only took me eleven years to find.", "I travelled with some people once. It was only ten years. I think about it all the time."], people="elf", cloak=True, cloth="#e8e4dc", second="#7a8ac0", hair="#dcd4e4", eyes="#5aa890", tall=0.94),
    p("Rask Nowhere", "knows the way", "the Crossed Signs", (6, -5), ["North is whichever way I'm walking. Isn't it?", "I left the tavern to find the privy. That was in spring. In another country."], man=True, role="guard", cloth="#3a6a4a", second="#2a2620", hair="#4a8a5a"),
    p("Mei Underleaf", "waits for the late one", "the Waiting Bench", (0, -4), ["He comes when it rains. You'll hear him before you see him.", "He took my umbrella and left me a leaf. I think it was a fair trade."], cloth="#d8a03a", second="#4a6a8a", hair="#3a2a20"),
],
"elunwyr-aelindor": [
    p("Elise Quill", "writes letters for others", "market", (6, -8), ["Tell me who it's for and I'll find the words. That's the whole of the job.", "People say the thing they mean on the way out of the door. I wait for that."], cloth="#2c4a7a", second="#e8e4dc", hair="#e0c070", eyes="#3a6ac0"),
    p("Ivo Tallow", "very good butler", "market", (12, -8), ["The tea is hot, the silver is polished, and the gentlemen in the garden will not be troubling us again.", "One simply does one's work, and sweeps up after."], man=True, tall=1.07, role="court", cloth="#1c1a20", second="#e8e4e0", hair="#1a181e", eyes="#a83038"),
],
"elunwyr-khazrun": [
    p("Hedda Tinsel", "smith", "market", (-8, -8), ["Knock on his armor. Go on. He likes it when people knock.", "We made one mistake once, the two of us. We've been putting things right ever since."], people="dwarf", cloth="#a83a30", second="#2a2628", hair="#d8a848"),
    p("Orrin Tinsel", "smith's brother", "market", (-3, -8), ["There's plenty of room in here. I keep a cat in the left leg.", "She's the short one. Don't tell her I said so."], people="dwarf", man=True, role="guard", tall=1.24, cloth="#8a94a0", second="#7a2c30"),
    *[p(n, f"breathes like {w}", "the Beaten Posts", o, [s, "Again! From the first breath!"], man=m, role="guard", cloth=c, hair=h) for n, w, o, m, c, h, s in [
        ("Suna Vale", "still water", (-14, -8), False, "#2c5a9a", "#1c2438", "Breathe in. Now be a pond."),
        ("Brand Cinder", "a bonfire", (-9, -12), True, "#d8582c", "#e8a838", "Set your heart on fire! Metaphorically!"),
        ("Ilka Gale", "a gale", (-3, -14), False, "#4a8a5a", "#d8d8d0", "Too slow. The wind's already gone."),
        ("Dorrin Clap", "a thunderclap", (4, -14), True, "#d8b830", "#d8a030", "I'm only good at one thing, so I do it very, very fast."),
        ("Petra Hollow", "a mountain", (10, -12), False, "#7a7468", "#3a3430", "I haven't moved since Tuesday."),
        ("Wisp Aldane", "mist", (15, -8), True, "#8ab0b8", "#7ac0b8", "What were we doing? Oh. Clouds."),
        ("Coral Finch", "a flower", (17, -3), False, "#d87a9a", "#3a2434", "Softly. It hurts more when it's soft."),
        ("Odo Sting", "an insect", (-16, -3), True, "#6a4a8a", "#2a2430", "A very small cut in a very good place.")]],
],
"hrimgard-frostgate": [
    p("Sigrun Red-Scarf", "keeps a promise", "the Red Scarf", (4, -4), ["Somebody tied it round my neck when I was cold. I'll tie it back round his.", "The world's not kind. It's still rather beautiful."], cloth="#5a4a3a", second="#c83a34", hair="#1e1a20"),
    p("Captain Rolf Ande", "cleans things", "the Kicked Wall", (30, -40), ["Whoever did this left mud all over the wall. Mud.", "It was sixty feet tall. I stood on its neck. My boots have never been the same."], man=True, role="guard", cloak=True, tall=0.92, cloth="#3a5a44", second="#e0d8c8", hair="#1e1c22"),
    p("Berrin Kettle", "cooks what you kill", "the Steaming Hollow", (-26, -14), ["Slime: rinse twice, salt it, dry it in the sun. Don't make that face.", "A mimic's just a crab with furniture. Butter and garlic."], people="dwarf", man=True, cloth="#6a5a3a", second="#d8d0b8", hair="#4a3a30"),
],
"hrimgard-skarnheim": [
    p("Hal Impossible", "watches fights", "market", (0, -8), ["Impossible! Nobody walks up to a man like that!", "That stance! That boot size! Who ARE you?"], man=True, role="guard", cloth="#7a8a9a", hair="#c8a058"),
],
"kaelthos-corallis": [
    p("Azhrak the Unending", "fries things", "market", (-6, -8), ["I have conquered eleven kingdoms. Do you want the large or the small?", "Employee of the month. Look. There is a ribbon."], people="demon", man=True, tall=1.08, cloth="#c83a30", second="#f0e8d8", hair="#2a2030", skin="#c8987c"),
    p("Yuba Lantern", "of the bath house", "the Lamplit Baths", (14, -62), ["Tell me your name. No, not all of it. Keep some back.", "Payment in work, not gold. The last one with gold ate half the staff."], old=True, cloth="#3a4a9a", second="#d8b040"),
],
"kaelthos-saltreach": [
    p("Captain Sable Finn", "going to be king of something", "market", (4, -8), ["I'm going to be king of the pirates' accountants. Somebody has to be.", "We lost the ship, the map and the cook. Best week of my life!"], cloth="#b83a30", second="#e0c890", hair="#1e1a1e"),
    p("Little Rook", "noodle cook", "the Beach Noodles", (0, 5), ["Nobody fights at my cart. The last two did the washing up for a month.", "Sand's free."], cloth="#e0d8c8", second="#3a8a7a", hair="#8a5030"),
],
"sahrun-qasira": [
    p("Dunstan Oakhide", "shield bearer", "market", (8, -8), ["They gave the others swords. I got a pot lid.", "You'd stand next to me? ...People don't, usually."], man=True, role="guard", cloak=True, cloth="#3a6a4a", second="#8a5a34", hair="#2a2624"),
    p("Bask the Champion", "never lost, except that time", "the Broken Ring", (-14, 6), ["It broke because I sneezed. That's the truth. Ask anyone who lived.", "The board goes up to nine thousand nine hundred. I asked for a bigger board."], man=True, tall=1.1, cloth="#c87a28", second="#4a2c6a", hair="#1c1a1e", turn=40),
],
"sahrun-sunspire": [
    p("Archer Vane", "remembers every sword", "the Hill of Swords", (0, -34), ["I've held every one of them. None of them was mine.", "Copies, all of them. Good copies."], man=True, cloak=True, cloth="#a83034", second="#1e1c20", hair="#d8d4d0", skin="#a07048"),
],
"sahrun-zahrat": [
    p("Dr. Lumen Ash", "does sums about everything", "market", (-6, -8), ["It isn't magic. It's vinegar, chalk and patience. Ten billion parts patience.", "Give me sand and fire and I'll give you eyes that see the moon. I'm serious."], cloth="#d8d0b0", second="#7a5a30", hair="#a8c890", eyes="#c83a3a"),
],
"aurelan-ruhnkar": [
    p("Sella Applemane", "wise merchant", "market", (-5, -8), ["Apples keep, wheat sells, and men who haggle badly pay for dinner.", "I was in charge of a harvest once. Several hundred of them."], people="beastfolk", cloak=True, cloth="#8a4a3a", second="#c8b088", hair="#a4623a", eyes="#c04a30"),
    p("Joss Penny", "peddler", "market", (-1, -8), ["I had a good year until she started eating.", "She's never been wrong about a price. She mentions it often."], man=True, cloth="#5a6a7a", second="#a89878", hair="#a8a090"),
    p("Brother Ostrin", "walks", "the Two Kings", (0, -30), ["Eighty-four thousand and six miles. You?", "The second king is waving back. It took me three visits to notice."], man=True, old=True, cloth="#b8743a", second="#7a3a2a"),
    p("Oona Broth", "noodle cook", "the Steppe Noodles", (0, 5), ["Next village is nine days. Have two bowls."], people="beastfolk", cloth="#e0d4c0", second="#a84a30"),
],
"aurelan-aerith": [
    p("Kell Seventyfour", "nearly there", "the Hundred Floors", (12, -64), ["Seventy-five's the one. Everybody says so just before they go up.", "I carry two swords. In case the first one gets shy."], man=True, role="guard", cloak=True, cloth="#1e1c24", second="#3a3a48", hair="#1a181e"),
],
"mordessa-cinderhold": [
    p("Great Lady Vermil", "retired calamity", "the Ember Baths", (-24, -12), ["I burned a continent once. Now my knees hurt. Mind the step.", "The water's perfect. It was a lake before I got in."], people="demon", tall=1.06, role="court", cloth="#a82430", second="#d8a040", hair="#d8404a"),
],
"mordessa-nyxmoor": [
    p("Alba of the First Floor", "keeper, waiting", "the Black Mausoleum", (10, -52), ["The master is away. The floors are swept every day, in case it's today.", "You may go in. You may not be able to come out. Wipe your feet."], people="demon", role="court", tall=1.04, cloth="#e8e4e0", second="#c8a848", hair="#1a181e", eyes="#d8b040"),
    p("Demiter Coil", "keeper, planning", "the Black Mausoleum", (16, -52), ["Just as the master planned. I'm sure he planned it. He must have.", "I have forty-one plans. In the first forty he is very pleased with me."], people="demon", man=True, role="court", tall=1.05, cloth="#c85a28", second="#2a2024", hair="#241e24"),
],
"mordessa-marrowfen": [
    p("Mira Dewdrop", "mayor of everybody", "the Bog Bench", (6, -6), ["Goblins on the left, wolves on the right, orcs in the kitchen. We all get along. Try the cake.", "I'm small, blue and in charge. It suits me."], people="demon", tall=0.9, cloth="#4a90c8", second="#e8e8f0", hair="#a8d0e8", eyes="#e0b840"),
],
}

if __name__ == "__main__":
    for name, who in LAND.items():
        path = ROOT / f"data/world/regions/{name}.json"
        d = json.loads(path.read_text())
        places = {e["name"] for e in d["eggs"] + d["lairs"]}
        for q in who:
            if q["by"] != "market" and q["by"] not in places:
                sys.exit(f"{q['name']}: nowhere called {q['by']!r} in {name}")
        if any(q["by"] == "market" for q in who) and not (d["towns"] and d["towns"][0].get("markets")):
            print(f"{name}: its first town has no market")
        d["known"] = who
        d["views"] = [v for v in d["views"] if not v["name"].startswith("known-")]
        d["views"] += [{"name": f"known-{i}", "lair": q["name"], "eye": [-2.5, -11, 5.4], "look": [0, 0, 3.6], "fov": 40} for i, q in enumerate(who, 1)]
        path.write_text(written(d))
    print(f"{sum(map(len, LAND.values()))} people worth meeting in {len(LAND)} regions")
