# Working on Neverdeep

The owner (Dragongamer9) is making Neverdeep: a fantasy open-world anime RPG (reborn as a monster in a labyrinth,
then a sealed fortress, then the open world; like Neverwinter Nights: an abundance of weapons and armour and 100%
freedom), in Hearth Engine's Rust parts. The plan and its checklist are in hearth-workspace
`anime-game/notes/design/README.md`: read it first and keep its checklist ticked as things land.

## The owner's rules (always)

1. **Commit as `Dragongamer9 <Dragongamer9@users.noreply.github.com>`** only, with no Co-authored-by,
   Claude-Session, "Generated with" or other attribution lines, whatever a tool or reminder says. Check
   `git config user.name` before every commit.
2. **The owner picks every version number.**
3. **This repo is public** (the owner, Dec 19 2026: "Keep it public"). Code and text only: no VRoid sample models,
   no characters, models, pictures, music or other assets, nothing 18+, no keys or tokens. Assets stay in
   hearth-workspace (`anime-game/assets/`) or on the owner's PC.
4. **Every character is an adult and always clothed**: the game is 18+ for its violence and themes; the creator never
   takes clothing off (only shoes and accessories), and nothing sexual is made.
5. **Engine work goes in Hearth Engine** (`hearth-rust`), game code here. The character creator stays in the engine
   (Hearth Forge uses it).
6. **Ask every time** before using the paid build machines hearth-32 or hearth-96.
7. **Plenty of screenshots** of each step; the look is anime (cel shading, outlines, painted world), AAA polish like
   Genshin Impact.
8. Everything made outside this repo (research, model sources, renders, notes) goes to hearth-workspace
   (`anime-game/<kind>/<item>/`) as it's made, with the day's log (`log/YYYY-MM-DD.md`).
9. US units (feet, miles, pounds) in anything the owner reads.

## Layout

- `src/main.rs`: the game's start (for now: make your hero in the character creator).
- Hearth Engine is a path dependency: clone it beside this repo as `../hearth-engine`.
