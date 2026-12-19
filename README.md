# Neverdeep

A fantasy open-world RPG that looks like watching an anime show. You're reborn as a monster at the bottom of a
labyrinth, climb out through a sealed fortress and its guardians, and then the whole world is yours: in the spirit of
the old Neverwinter Nights, there's an abundance of weapons, armour and gear to find, and you're free to do what you
want. Action fighting (swords, magic, fists, powers), a story, and slice-of-life between the fights.

For adults (18+). Built in Hearth Engine (its Rust parts).

**Status:** early. The character creator works (body, face, hair, outfits, makeup, extras, physics); the world comes next.

## Where things are

- `src/main.rs`: the game. For now it opens the character creator to make your hero.
- The engine: [Hearth Engine](https://github.com/Hearth-Organization/hearth-engine) (`hearth-rust/`). The character
  creator lives there (`hearth-game` and `hearth-charmaker`) because other Hearth apps use it too: Hearth Forge makes
  characters, outfits, weapons, items and monsters for this game with it.
- The plan and design notes: the owner's workspace (`anime-game/notes/design`).
- Characters, models, music and other assets are not kept in this repo.

## Build and run

Clone Hearth Engine beside this repo (`../hearth-engine`), then:

```
cargo run --release -- --base path/to/character.vrm
```

Without `--base` it uses the first `.vrm` in `~/Hearth/Creator` (or `~/hearth-creator`), with its part packs in
`mods/` there.
