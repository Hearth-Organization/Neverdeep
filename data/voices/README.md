# What the people say, and who says it

Text and casting only; no sound is kept here. The sound is made with Hearth Voice Studio on the owner's PC (`tools/record_voices.py`).

| File | What it is |
| --- | --- |
| `lines.json` | 1,604 lines anybody of the right sort can say: greetings for all 34 trades, the watch, shops, weather, festivals, fear, gossip for each of the 18 regions, how people take a monster, and seven kinds of enemy |
| `known.json` | the 52 people worth meeting: six new lines each, the ones already in their region's file (`says`), and the voice each one has |
| `voices.json` | 65 voices for townsfolk (4 of them children's) and 22 with an effect, for enemies and one man in armor |

`python3 tools/check_voices.py` checks all of it and prints the counts.

## A line

    {"id": "baker-greet-01", "text": "...", "who": {"trade": ["baker"], "people": "any", "continent": "any", "tone": "warm"}, "when": "greet"}

- `who`: every part has to fit the speaker; `"any"` fits everyone. The trades and peoples are the game's own words
  (`folk.rs`, and `of the watch`, `of the castle`, `trader` from `people.rs`).
- `who.role`: child, farmer, fisher, priest, noble, sailor, miner, beggar, drunk. **The game has none of these yet**, so
  such a line has `"trade": []` (nobody says it by mistake). When the game gets them, match on `role`.
- `who.foe`: goblin, orc, kobold, lizardfolk, skeleton, vampire, dark-elf. `foes` at the top of the file lists which of
  `data/monsters.json`'s forms speak as each (hobgoblins and bugbears speak as orcs).
- `when`: what's happening. Mostly it's what it says; these need care:
  `hurt` and `death-near` are the **speaker** hurt or dying; `low-health` is someone seeing the **hero** bleeding;
  `swimming` is the hero dripping wet; `riding` is the hero on a mount; `monster-player` is the hero being a monster;
  `scared` is danger close by; `work` is said to themselves while working.
- `about` (some lines): narrows `when`. **Never play a line with an `about` the game isn't sure of.**
  People: `drawn-sword` (under `passing`: the hero has a blade out), `gate`, `suspicion`, `alarm`, `calling` (wares, to
  the whole street), `buying`, `selling`, `no-money`, `play`, `blessing`, `wet`, `bleeding`; `fear`, `curiosity`,
  `prejudice`, `kindness` (to a monster: choose by how the town feels about the hero, and let one person keep to one).
  Enemies: `taunt`, `order` (needs a friend near), `help`, `dying`, `win` (only once the hero is down).
- `region` and `names` (gossip): said only in that region; `names` are the places and people it speaks of, as they're
  written in the region's file, so the game can mark them on the map once heard.

The words on the screen must be the line being spoken. `Someone::talk` in `folk.rs` still has its own small talk with no
voice; use these in its place.

## Who gets which voice

A person keeps one voice for good. Choose it from the same number that makes their face, never at random:

1. Known by name: the `voice` in `known.json`.
2. Otherwise keep the voices with their sex, `old` if they're old (young and adult both do for everyone else), and their
   people in `fits.peoples`. There are always at least three.
3. If any of those list their trade in `fits.trades`, keep only those.
4. Pick by the person's number: `Dice::new(number ^ 0x701CE)`, then `pick`. The list must be in the file's order; add new
   voices at the end of the file (some people will still change voice when one is added).
5. Give them their own shade: a further pitch of up to 3 % either way from the same dice, so two bakers with one voice
   aren't twins. Keep the voice's `pitch` and the shade together within 12 %.

For enemies: `fits.foes`, the sex if the form has one, and `rank` `leader` for chiefs, captains, lords and bosses.

`design` is how Voice Studio is asked to make the voice (once; it's kept there as "Neverdeep <id>"), `speed` goes to the voice maker, and `pitch` (percent) is added by the
game when it plays, so the takes themselves are at their natural pitch.

## Which line

1. Take the lines that fit the speaker and the moment. Prefer the closest: their role, trade or people first (about half
   the time), then their continent's or region's, then anybody's.
2. For anybody's lines, keep to the voice's `fits.tones` when at least three of them do; otherwise use them all. That's
   what gives a person a temper, and only those are recorded (below).
3. **No line twice in 5 minutes**, whoever says it. Remember the time each line was last heard by the player (heard, not
   chosen). If everything that fits was heard, say nothing. For shouted things in a fight, 90 seconds is enough if a
   camp runs dry.
4. **At most three voices at once** near the player. A fourth waits up to 2 seconds and is then dropped. Who wins:
   someone the player is talking to, then danger (`scared`, `alarm`, `battle`), then a reaction to the hero, then street talk.
5. One person doesn't speak again within 20 seconds unless spoken to, and people passing greet the hero only now and then
   (about one in six), or every street is a chorus.
6. A reaction (`bump`, `swimming`, `drawn-sword`...) starts within half a second or not at all, and once each time it happens.

## How far it carries

| Said how | Which | Full volume within | Gone by |
| --- | --- | --- | --- |
| Muttered | `work`, `hurt`, `death-near`, shy tone | 5 ft | 25 ft |
| Talking | `greet`, `gossip`, `thanks`, `farewell`, `passing`, most others | 8 ft | 45 ft |
| Called | `calling`, `play`, `festival`, `bump` | 15 ft | 120 ft |
| Shouted | `alarm`, `scared`, `battle` | 30 ft | 300 ft |

Walls between take off about 10 dB and the high end. Lower music and street noise a little under anyone the player is
talking to.

## The effects

Made once into the recording (they need more than the 12 % the game can do), in this order:

- `pitch`: percent, keeping the length. `copy`: the same take again at its own `pitch` (percent from the first take),
  `gain_db` against the main one, starting `delay_ms` later.
- `highpass_hz`, `lowpass_hz`: 12 dB an octave. `drive`: soft clipping, 0 to 1.
- `tremolo`: `hz` and `depth` 0 to 1 (the rattle in a growl); 0 is off.
- `noise`: breath above 4,000 Hz at `gain_db`; `follow` true follows the voice's loudness (the hiss). -60 is off.
- `reverb`: `seconds` to fade, `mix` 0 to 1. Keep it even where the game adds a cave's own echo.

These numbers are a first guess on paper. Nobody has heard them yet: listen to one line of each and tune.

## Recording

    python3 tools/check_voices.py --takes takes.json

writes every (voice, line, text) somebody can really say, and leaves out the rest. It's a lot, so either make them in
the background and keep them by voice and line id, or start with the known people, the enemies and one region.
Don't put the sound in this repo: it's public, and it holds code and text only.

## Adding more

1. Add a line to `lines.json`, one to a line of the file, with the next number for its id. 3 to 18 words, plain ASCII,
   spoken English, feet and miles. Never reuse an id: recordings are kept by it.
2. Our own words only: nothing quoted from a show, game or book. Nothing sexual. Children only play and say hello.
3. A new trade in `folk.rs` needs 8 greetings and at least one man's and one woman's voice listing it. A new region
   needs 20 lines of gossip that name places in its file.
4. Someone new in a region's `known` needs 6 to 10 lines and a voice in `known.json`.
5. Run `python3 tools/check_voices.py` until it says `all right`.
