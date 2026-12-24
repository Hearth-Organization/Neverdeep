#!/usr/bin/env python3
"""Checks what the people say (data/voices): every id is its own, no line is said twice, every trade, people and
continent is one the game has, gossip only names places that are in its region, lengths are right for speaking, and every
sort of person has voices to be given. Prints how many lines there are of each kind.

    python3 tools/check_voices.py
    python3 tools/check_voices.py --takes takes.json     also writes what to record: every line with each voice that needs it

The trades, peoples and continents are read from Hearth Engine's folk.rs when it's cloned beside this repo; without it,
from the copy below (the check says so)."""
import collections, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VOICES = ROOT / "data/voices"
FOLK = ROOT.parent / "hearth-engine/hearth-rust/hearth-game/src/folk.rs"
PEOPLE_RS = ROOT.parent / "hearth-engine/hearth-rust/hearth-game/examples/region_parts/people.rs"

# the game's own lists, as they were on Dec 24, 2026
TRADES = {"baker", "weaver", "mason", "carpenter", "cooper", "tanner", "smith's hand", "potter", "candle maker", "scribe", "apothecary", "ferryman", "porter", "tailor", "cobbler", "brewer", "washer", "gardener", "messenger", "lamplighter", "carter", "glassblower", "bookbinder", "minstrel", "stable hand", "fishmonger", "dyer", "rope maker", "clerk", "innkeeper", "elder", "of the watch", "of the castle", "trader"}
PEOPLES = {"human", "elf", "dwarf", "beastfolk", "demon"}
CONTINENTS = {"Valdmere", "Mordessa", "Sahrun", "Elunwyr", "Kaelthos", "Hrimgard", "Aurelan"}

TONES = {"warm", "gruff", "shy", "proud", "weary", "merry", "sly", "formal"}
WHENS = {"greet", "passing", "shop", "rain", "night", "festival", "scared", "hurt", "monster-player", "low-health", "swimming", "riding", "thanks", "bump", "farewell", "gossip", "battle", "death-near", "work"}
KOKORO = set("af_alloy af_aoede af_bella af_heart af_jessica af_kore af_nicole af_nova af_river af_sarah af_sky am_adam am_echo am_eric am_fenrir am_liam am_michael am_onyx am_puck am_santa bf_alice bf_emma bf_isabella bf_lily bm_daniel bm_fable bm_george bm_lewis".split())
WORDS = (3, 18)
# capital letters in the middle of gossip that aren't places: titles, and words that always have one
TITLES = {"I", "Lady", "Mayor", "Captain", "Dame", "Brother", "Dr", "Khan", "Monday", "Tuesday", "Wednesday"}
# things too many regions have to be a place's name
COMMON = {"farm", "pier", "boat", "camp", "floe", "wreck", "iceberg", "lighthouse", "sky stone"}

wrong = []
def bad(why):
    wrong.append(why)

def load(name):
    try:
        return json.loads((VOICES / name).read_text())
    except (OSError, ValueError) as e:
        sys.exit(f"{VOICES / name}: {e}")

def games_lists():
    """The trades, peoples and continents, from the game's source if it's here."""
    if not FOLK.exists():
        print("(Hearth Engine isn't beside this repo: checked against the copied lists)")
        return TRADES, PEOPLES, CONTINENTS
    s = FOLK.read_text()
    listed = re.search(r"const TRADES: &\[&str\] = &\[(.*?)\];", s, re.S)
    trades = set(re.findall(r'"([^"]+)"', listed.group(1))) | {"elder"}
    given = re.search(r"let trade = match role \{(.*?)\};", PEOPLE_RS.read_text(), re.S) if PEOPLE_RS.exists() else None
    trades |= set(re.findall(r'Some\("([^"]+)"\)', given.group(1))) if given else {"of the watch", "of the castle", "trader"}
    peoples = set(re.findall(r'People::\w+ => "(\w+)"', s))
    lands = set(re.findall(r'^        "(\w+)"(?: if [^\n]*?)? => Land \{', s, re.M)) | {"Valdmere"}
    if (trades, peoples, lands) != (TRADES, PEOPLES, CONTINENTS):
        print("(the game's lists have changed since the copy in this file: bring it up to date)", sorted(trades ^ TRADES), sorted(peoples ^ PEOPLES), sorted(lands ^ CONTINENTS))
    return trades, peoples, lands

def plain(t):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", t.lower().replace("'", "")).split())

def places(region):
    """Every name in a region's file (its pictures' names left out), and the parts of its own."""
    out = set()
    def walk(v):
        if isinstance(v, dict):
            if isinstance(v.get("name"), str):
                out.add(v["name"].replace(" (far)", ""))
            for k, w in v.items():
                if k not in ("views", "views_before"):
                    walk(w)
        elif isinstance(v, list):
            for w in v:
                walk(w)
    walk(region)
    out |= set(re.split(r",? and the |, | under the | in the | and ", region["name"]))
    return {n for n in out if n not in COMMON}

def core(name):
    return re.sub(r"^the ", "", name, flags=re.I)

def text(ident, t, said):
    n = len(t.split())
    if not WORDS[0] <= n <= WORDS[1]:
        bad(f"{ident}: {n} words: {t}")
    if t != t.strip() or t[-1] not in ".!?" or re.search(r"[^ -~]", t):
        bad(f"{ident}: ends or is written oddly: {t}")
    k = plain(t)
    if k in said:
        bad(f"{ident}: said already by {said[k]}: {t}")
    said.setdefault(k, ident)

def among(ident, what, given, known):
    if given == "any":
        return
    if not isinstance(given, list):
        return bad(f"{ident}: {what} should be a list or \"any\"")
    for g in given:
        if g not in known:
            bad(f"{ident}: no {what} called {g!r}")

# who lives where (folk.rs `land`), so nobody records a dwarf's gossip for a land with no dwarfs
LIVES = {"Valdmere": "human beastfolk elf dwarf", "Mordessa": "demon human beastfolk elf", "Sahrun": "human beastfolk elf", "Elunwyr": "elf human beastfolk dwarf", "Kaelthos": "human beastfolk elf", "Hrimgard": "human dwarf beastfolk", "Aurelan": "human beastfolk"}

def casting(voices, sex, old, people, trade):
    """The voices someone can be given (README.md, "Who gets which voice"): the game picks one by the person's number."""
    fit = lambda v, what, one: v["fits"][what] == "any" or one in v["fits"][what]
    can = [v for v in voices if v["sex"] == sex and (v["age"] == "old") == old and fit(v, "peoples", people)]
    return [v for v in can if fit(v, "trades", trade)] or can

def takes(talk, known, cast, trades, peoples):
    """Every (voice, line) that can be heard, so nothing else is recorded."""
    folk = [v for v in cast["voices"] if v["age"] != "child"]
    plays = collections.defaultdict(set)
    for sex in ("woman", "man"):
        for old in (False, True):
            for p in peoples:
                for t in trades:
                    for v in casting(folk, sex, old, p, t):
                        plays[v["id"]].add((p, t))
    everyone = cast["voices"] + cast["monsters"]
    groups = collections.defaultdict(list)
    out = []
    for e in talk["lines"]:
        who = e["who"]
        if "role" in who or "foe" in who:
            key = "roles" if "role" in who else "foes"
            out += [(v["id"], e["id"]) for v in everyone if set(v["fits"].get(key, [])) & set(who[key[:-1]])]
        elif who["trade"] == "any" and who["people"] == "any":
            groups[e["when"], e.get("about"), e.get("region"), str(who["continent"])].append(e)
        else:
            can = lambda p, t: (who["trade"] == "any" or t in who["trade"]) and (who["people"] == "any" or p in who["people"])
            out += [(v["id"], e["id"]) for v in folk if any(can(*x) for x in plays[v["id"]])]
    for of in groups.values():
        where = of[0]["who"]["continent"]
        live = set(peoples) if where == "any" else set(LIVES[where[0]].split())
        for v in folk:
            if v["fits"]["peoples"] != "any" and not live & set(v["fits"]["peoples"]):
                continue
            own = [e for e in of if e["who"]["tone"] in v["fits"]["tones"]]
            out += [(v["id"], e["id"]) for e in (own if len(own) >= 3 else of)]
    out += [(q["voice"], s["id"]) for q in known["people"] for s in q["says"] + q["lines"]]
    return sorted(set(out))

def main():
    trades, peoples, lands = games_lists()
    regions = {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / "data/world/regions").glob("*.json"))}
    named = {k: places(r) for k, r in regions.items()}
    forms = {f["name"] for f in json.loads((ROOT / "data/monsters.json").read_text())["forms"]}
    talk, known, cast = load("lines.json"), load("known.json"), load("voices.json")
    roles, foes, lines = set(talk["roles"]), talk["foes"], talk["lines"]
    ids, said = collections.Counter(), {}

    # what anybody says
    greets, foe_lines, gossip, whens, for_role = (collections.Counter() for _ in range(5))
    for e in lines:
        i, who = e["id"], e["who"]
        ids[i] += 1
        text(i, e["text"], said)
        among(i, "trade", who["trade"], trades)
        among(i, "people", who["people"], peoples)
        among(i, "continent", who["continent"], lands)
        among(i, "role", who.get("role", "any"), roles)
        among(i, "foe", who.get("foe", "any"), foes)
        if who["tone"] not in TONES:
            bad(f"{i}: no tone called {who['tone']!r}")
        if e["when"] not in WHENS:
            bad(f"{i}: no time called {e['when']!r}")
        special = "role" in who or "foe" in who
        if special != (who["trade"] == []):
            bad(f"{i}: only lines for a role or a foe have no trade")
        whens[e["when"]] += 1
        if e["when"] == "greet" and not special and who["trade"] != "any":
            greets.update(who["trade"])
        foe_lines.update(who.get("foe", []))
        for_role.update(who.get("role", []))
        if "region" in e:
            r = e["region"]
            if r not in regions:
                bad(f"{i}: no region called {r!r}")
                continue
            if who["continent"] != [regions[r]["continent"]]:
                bad(f"{i}: {r} isn't in {who['continent']}")
            gossip[r] += bool(e["names"])
            for n in e["names"]:
                if n not in named[r]:
                    bad(f"{i}: {n!r} isn't in {r}")
            # a name from somewhere else, or one that's nowhere at all
            here = {w for n in named[r] for w in re.findall(r"[\w-]+", n)} | {n for k in regions[r]["known"] for n in k["name"].split()} | lands | TITLES
            for sentence in re.split(r"(?<=[.!?:]) ", e["text"]):
                for w in re.findall(r"(?<![\w'-])[A-Z][\w-]*", sentence)[0 if not sentence[0].isupper() else 1:]:
                    if w not in here:
                        bad(f"{i}: who or where is {w!r}? It isn't in {r}: {e['text']}")
            for other, theirs in named.items():
                for n in theirs - named[r]:
                    if other != r and len(core(n)) > 3 and core(n) in e["text"] and re.search(rf"(?<!\w){re.escape(core(n))}(?!\w)", e["text"]) and not any(core(n) in m for m in e["names"]):
                        bad(f"{i}: {n!r} is in {other}, not {r}")
    for t in trades:
        if greets[t] < 8:
            bad(f"only {greets[t]} greetings for {t!r}")
    for f, of in foes.items():
        if foe_lines[f] < 25:
            bad(f"only {foe_lines[f]} lines for {f!r}")
        for n in of:
            if n not in forms:
                bad(f"foe {f!r}: no form called {n!r}")
    for r in regions:
        if gossip[r] < 20:
            bad(f"only {gossip[r]} lines of gossip name somewhere in {r}")
    if len(lines) < 1400:
        bad(f"only {len(lines)} lines")

    # the voices
    voices = {v["id"]: v for v in cast["voices"] + cast["monsters"]}
    for v in cast["voices"] + cast["monsters"]:
        i, fits = v["id"], v["fits"]
        if sum(w["id"] == i for w in cast["voices"] + cast["monsters"]) > 1:
            bad(f"two voices called {i!r}")
        for part in v["kokoro"].split("+"):
            m = re.fullmatch(r"(\w+?)(?:\((\d+)\))?", part)
            if not m or m.group(1) not in KOKORO:
                bad(f"voice {i}: Kokoro has no {part!r}")
        if not 0.8 <= v["speed"] <= 1.2 or not -12 <= v["pitch"] <= 12:
            bad(f"voice {i}: too fast, slow, high or low")
        if v["age"] not in ("child", "young", "adult", "old"):
            bad(f"voice {i}: no age called {v['age']!r}")
        among(f"voice {i}", "trade", fits["trades"], trades)
        among(f"voice {i}", "people", fits["peoples"], peoples)
        among(f"voice {i}", "tone", fits["tones"], TONES)
        among(f"voice {i}", "role", fits.get("roles", []), roles)
        among(f"voice {i}", "foe", fits.get("foes", []), foes)
    same = collections.Counter((v["kokoro"], v["speed"], v["pitch"], json.dumps(v.get("effect"))) for v in voices.values())
    for k, n in same.items():
        if n > 1:
            bad(f"{n} voices are the same: {k}")
    folk = [v for v in cast["voices"] if v["age"] != "child"]
    fit = lambda v, what, one: v["fits"][what] == "any" or one in v["fits"][what]
    for sex in ("woman", "man"):
        for old in (False, True):
            for p in sorted(peoples):
                n = sum(v["sex"] == sex and (v["age"] == "old") == old and fit(v, "peoples", p) for v in folk)
                if n < 3:
                    bad(f"only {n} voices for {'an old' if old else 'a'} {p} {sex}")
        for t in sorted(trades):
            if not any(v["sex"] == sex and fit(v, "trades", t) for v in folk):
                bad(f"no {sex}'s voice for {t!r}")
    for f in foes:
        if sum(f in v["fits"].get("foes", []) for v in cast["monsters"]) < 2:
            bad(f"too few voices for {f!r}")

    # the people worth meeting
    met = {(r, k["name"]): k for r, d in regions.items() for k in d["known"]}
    own = 0
    for q in known["people"]:
        k = met.pop((q["region"], q["name"]), None)
        if not k:
            bad(f"known: nobody called {q['name']!r} in {q['region']}, or twice")
            continue
        v = voices.get(q["voice"])
        if not v:
            bad(f"known: {q['name']} has no voice called {q['voice']!r}")
        elif (v["sex"], v["age"] == "old") != ("man" if k["man"] else "woman", k["old"]):
            bad(f"known: {q['name']}'s voice ({q['voice']}) isn't their age or sex")
        if [s["text"] for s in q["says"]] != k["says"] or q["trade"] != k["trade"]:
            bad(f"known: {q['name']} isn't as the region's file has them now")
        if not 6 <= len(q["lines"]) <= 10:
            bad(f"known: {len(q['lines'])} lines for {q['name']}")
        ids.update(s["id"] for s in q["says"] + q["lines"])
        own += len(q["lines"])
        for e in q["lines"]:
            text(e["id"], e["text"], said)
            if e["tone"] not in TONES:
                bad(f"{e['id']}: no tone called {e['tone']!r}")
    for r, n in met:
        bad(f"known: {n} of {r} has no lines")
    bad_ids = [i for i, n in ids.items() if n > 1]
    for i in bad_ids:
        bad(f"id {i!r} is used {ids[i]} times")

    row = lambda name, c: print(f"{name}: " + ", ".join(f"{k} {n}" for k, n in sorted(c.items(), key=lambda x: (-x[1], str(x[0])))))
    print(f"{len(lines)} lines anybody can say, {own} of their own for {len(known['people'])} people worth meeting, {len(cast['voices'])} voices and {len(cast['monsters'])} with an effect")
    row("by when", whens)
    row("by tone", collections.Counter(e["who"]["tone"] for e in lines))
    row("greetings by trade", greets)
    row("gossip naming somewhere there", gossip)
    row("enemies", foe_lines)
    row("roles the game hasn't got yet", for_role)
    words = [len(e["text"].split()) for e in lines]
    print(f"words in a line: {min(words)} to {max(words)}, {sum(words) / len(words):.1f} on average")
    record = takes(talk, known, cast, trades, peoples)
    texts = {e["id"]: e["text"] for e in lines + [s for q in known["people"] for s in q["says"] + q["lines"]]}
    unsaid = set(texts) - {i for _, i in record}
    if unsaid:
        bad(f"lines no voice can say: {sorted(unsaid)}")
    spoken = sum(len(texts[i].split()) for _, i in record)
    print(f"to record: {len(record)} takes, about {spoken / 150 / 60:.0f} hours of speech at 150 words a minute")
    if "--takes" in sys.argv[1:]:
        to = pathlib.Path(sys.argv[sys.argv.index("--takes") + 1])
        to.write_text("[\n" + ",\n".join(json.dumps({"voice": v, "line": i, "text": texts[i]}) for v, i in record) + "\n]\n")
        print(f"written to {to}")
    if wrong:
        print(f"\n{len(wrong)} wrong:\n  " + "\n  ".join(wrong))
        sys.exit(1)
    print("all right")

if __name__ == "__main__":
    main()
