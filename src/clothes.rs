//! The outfits players can find (data/clothes.json). Modern clothes (hoodies, blazers, tactical gear) are rare finds
//! (the owner, Dec 22, 2026): never in ordinary loot, in shops or on townspeople, and only now and then in a treasure.

use serde::Deserialize;

/// Where clothes come from.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Source {
    /// What monsters drop and ordinary chests hold.
    Loot,
    Shop,
    /// What people in towns wear.
    Townsfolk,
    /// The few treasures that may hold something from another world (where they are is still open).
    Treasure,
}

#[derive(Clone, Debug, Deserialize)]
pub struct Outfit {
    pub id: String,
    pub name: String,
    pub modern: bool,
}

#[derive(Clone, Debug, Deserialize)]
pub struct Clothes {
    /// A treasure holds a modern outfit one time in this many.
    pub modern_one_in: u32,
    pub outfits: Vec<Outfit>,
}

impl Clothes {
    pub fn built_in() -> Self {
        serde_json::from_str(include_str!("../data/clothes.json")).expect("data/clothes.json reads")
    }

    /// The outfit found there, from two rolls of 0..1: whether it's a modern one, then which.
    pub fn find(&self, source: Source, luck: f32, pick: f32) -> Option<&Outfit> {
        let modern = source == Source::Treasure && self.modern_one_in > 0 && luck < 1.0 / self.modern_one_in as f32;
        let from: Vec<&Outfit> = self.outfits.iter().filter(|o| o.modern == modern).collect();
        from.get(((pick * from.len() as f32) as usize).min(from.len().saturating_sub(1))).copied()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn modern_clothes_are_rare() {
        let c = Clothes::built_in();
        assert_eq!((c.outfits.len(), c.outfits.iter().filter(|o| o.modern).count()), (26, 11));
        let roll = |k: u32| (k as f32 + 0.5) / 10_000.0;
        for source in [Source::Loot, Source::Shop, Source::Townsfolk] {
            assert!((0..10_000).all(|k| c.find(source, roll(k), roll(k * 37 % 10_000)).is_some_and(|o| !o.modern)), "a modern outfit from {source:?}");
        }
        let found = (0..10_000).filter(|k| c.find(Source::Treasure, roll(*k), roll(k * 37 % 10_000)).is_some_and(|o| o.modern)).count();
        assert_eq!(found, 10_000 / c.modern_one_in as usize);
    }

    #[test]
    fn every_outfit_can_be_found() {
        let c = Clothes::built_in();
        for (luck, modern) in [(0.0, true), (0.9, false)] {
            let n = c.outfits.iter().filter(|o| o.modern == modern).count();
            let found: std::collections::BTreeSet<&str> = (0..n).filter_map(|k| c.find(Source::Treasure, luck, (k as f32 + 0.5) / n as f32)).map(|o| o.id.as_str()).collect();
            assert_eq!(found.len(), n);
        }
    }
}
