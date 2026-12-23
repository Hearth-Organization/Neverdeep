//! Neverdeep. For now the game starts where every run will: making your hero in the character creator (Hearth
//! Engine's, the same one Hearth Forge uses). `neverdeep [--base character.vrm]`.

// (the outfits and their finds: read by the loot, which comes next)
#[allow(dead_code)]
mod clothes;
mod monsters;

use std::path::{Path, PathBuf};

use hearth_game::{creator, Game, Settings};

/// The character to start from: `--base`, else the first .vrm in the creator's folder (~/Hearth/Creator, then
/// ~/hearth-creator on the owner's PC).
fn base_character(args: &[String]) -> Option<PathBuf> {
    if let Some(i) = args.iter().position(|a| a == "--base") {
        return args.get(i + 1).map(PathBuf::from);
    }
    let home = std::env::var_os("HOME").map(PathBuf::from)?;
    for dir in [home.join("Hearth/Creator"), home.join("hearth-creator")] {
        if let Some(vrm) = first_vrm(&dir) {
            return Some(vrm);
        }
    }
    None
}

fn first_vrm(dir: &Path) -> Option<PathBuf> {
    let mut vrms: Vec<PathBuf> = std::fs::read_dir(dir).ok()?.flatten().map(|e| e.path()).filter(|p| p.extension().is_some_and(|x| x.eq_ignore_ascii_case("vrm"))).collect();
    vrms.sort();
    vrms.into_iter().next()
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let Some(base) = base_character(&args) else {
        eprintln!("Neverdeep needs a character to start from: run it with --base character.vrm, or put one in ~/Hearth/Creator.");
        std::process::exit(2);
    };
    // the creator reads its part packs from mods/ and saves to characters/ beside the base character
    if let Some(dir) = base.parent().filter(|d| !d.as_os_str().is_empty()) {
        let _ = std::env::set_current_dir(dir);
    }
    let mut game = Game::new("Neverdeep");
    game.update.add("creator", creator::system);
    game.add_ui("creator", creator::layer);
    let result = hearth_game::run(game, Settings::default(), move |g, _r, _audio| {
        if let Err(e) = creator::open(&mut g.world, &base) {
            eprintln!("{e}");
        }
    });
    if let Err(e) = result {
        eprintln!("{e}");
        std::process::exit(1);
    }
}
