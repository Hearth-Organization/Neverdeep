//! Every monster you can start as or evolve into (data/monsters.json, written by tools/make_monsters.py): 14
//! families, each with several weak starts that level up and pick branching evolutions; the human-like last forms
//! open the character creator for their look. Wings, horns and tails come from evolving, not from the creator.

use serde::Deserialize;

/// How towns take a form.
#[derive(Clone, Copy, Debug, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "lowercase")]
pub enum Towns {
    /// Walks in like anyone.
    Accepted,
    /// Passes while disguised; found out, it's hunted.
    Hidden,
    /// Let in only with a fight or a deal.
    Feared,
    /// Attacked on sight.
    Hunted,
}

#[derive(Clone, Debug, Deserialize)]
pub struct Evolution {
    pub to: String,
    /// The level it opens at.
    pub level: u32,
    /// A deed it also needs (empty: none).
    pub needs: String,
}

#[derive(Clone, Debug, Deserialize)]
pub struct Form {
    pub id: String,
    pub name: String,
    pub family: String,
    /// 1: a start; up to 4.
    pub stage: u32,
    /// Can be picked at the start of a new game.
    pub start: bool,
    /// Human-like: the character creator styles its look.
    pub human_form: bool,
    /// The body plan its model and moves use (blob, crawler, skeleton, humanoid, serpent, dragon, ...).
    pub body: String,
    /// Height or length, in feet.
    pub size_ft: f32,
    pub skills: Vec<String>,
    pub weak_to: String,
    pub towns: Towns,
    pub evolves_to: Vec<Evolution>,
}

#[derive(Clone, Debug, Deserialize)]
pub struct Monsters {
    pub families: Vec<String>,
    pub forms: Vec<Form>,
}

impl Monsters {
    /// The list built into the game.
    pub fn built_in() -> Monsters {
        serde_json::from_str(include_str!("../data/monsters.json")).expect("data/monsters.json is valid")
    }

    pub fn get(&self, id: &str) -> Option<&Form> {
        self.forms.iter().find(|f| f.id == id)
    }

    /// What a new game can start as, family by family.
    pub fn starts(&self, family: &str) -> Vec<&Form> {
        self.forms.iter().filter(|f| f.start && f.family == family).collect()
    }

    /// What this form can become at `level` (deeds aside).
    pub fn open_at(&self, id: &str, level: u32) -> Vec<&Form> {
        self.get(id).map(|f| f.evolves_to.iter().filter(|e| e.level <= level).filter_map(|e| self.get(&e.to)).collect()).unwrap_or_default()
    }

    /// Every last form a start can end as.
    pub fn endings(&self, id: &str) -> Vec<&Form> {
        let mut out: Vec<&Form> = Vec::new();
        let mut todo = vec![id];
        let mut seen = std::collections::HashSet::new();
        while let Some(i) = todo.pop() {
            if !seen.insert(i) {
                continue;
            }
            let Some(f) = self.get(i) else { continue };
            if f.evolves_to.is_empty() {
                out.push(f);
            }
            todo.extend(f.evolves_to.iter().map(|e| e.to.as_str()));
        }
        out
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_family_has_starts_and_a_human_form_or_a_great_beast() {
        let m = Monsters::built_in();
        assert_eq!(m.families.len(), 14);
        for fam in &m.families {
            assert!(m.starts(fam).len() >= 3, "{fam} has few starts");
            assert!(m.forms.iter().any(|f| &f.family == fam && f.evolves_to.is_empty()), "{fam} has no last form");
        }
        assert!(m.forms.iter().filter(|f| f.start).count() >= 50);
    }

    #[test]
    fn evolutions_go_somewhere_real_and_upward() {
        let m = Monsters::built_in();
        for f in &m.forms {
            assert!(m.families.contains(&f.family), "{} in no family", f.id);
            for e in &f.evolves_to {
                let to = m.get(&e.to).unwrap_or_else(|| panic!("{} evolves into missing {}", f.id, e.to));
                assert!(to.stage > f.stage, "{} → {} doesn't go up", f.id, e.to);
                assert!(e.level > 0);
            }
            assert!(f.size_ft > 0.0);
        }
    }

    #[test]
    fn every_start_can_end_somewhere_and_most_can_look_human() {
        let m = Monsters::built_in();
        let starts: Vec<&Form> = m.forms.iter().filter(|f| f.start).collect();
        for s in &starts {
            assert!(!m.endings(&s.id).is_empty(), "{} never ends", s.id);
        }
        let human = starts.iter().filter(|s| m.endings(&s.id).iter().any(|e| e.human_form)).count();
        assert!(human * 10 >= starts.len() * 7, "only {human} of {} starts can reach a human form", starts.len());
        // every form can be reached from some start
        for f in &m.forms {
            assert!(f.start || m.forms.iter().any(|g| g.evolves_to.iter().any(|e| e.to == f.id)), "{} can't be reached", f.id);
        }
    }

    #[test]
    fn a_slime_opens_its_first_evolution_at_15() {
        let m = Monsters::built_in();
        assert!(m.open_at("slime", 14).is_empty());
        assert_eq!(m.open_at("slime", 15)[0].id, "great-slime");
        let ends: Vec<&str> = m.endings("slime").iter().map(|f| f.id.as_str()).collect();
        assert!(ends.contains(&"slime-lord") && ends.contains(&"demon-slime"));
    }
}
