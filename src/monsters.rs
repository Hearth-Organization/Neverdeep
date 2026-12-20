//! Every monster you can start as or evolve into (data/monsters.json, written by tools/make_monsters.py): 14
//! families, each a wide tree of five stages (levels 10, 25, 45, 70), where every form can go several ways (to any
//! next-stage form that shares one of its roles, some needing a deed, a few crossing into another family), and every
//! evolution also picks an Aspect (fire, frost, ...). The human-like forms open the character creator for their look.
//! Wings, horns and tails come from evolving, not from the creator.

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
    /// 1: a start; up to 5 (legends, most needing a deed).
    pub stage: u32,
    /// What it's good at (brute, swift, caster, tank, swarm, stealth, human): evolutions follow shared roles.
    pub roles: Vec<String>,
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

/// An Aspect picked on every evolution, over the form: what it gives and what it then fears.
#[derive(Clone, Debug, Deserialize)]
pub struct Aspect {
    pub gives: String,
    pub weak_to: String,
}

#[derive(Clone, Debug, Deserialize)]
pub struct Monsters {
    pub families: Vec<String>,
    pub aspects: std::collections::BTreeMap<String, Aspect>,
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
    fn every_family_is_a_wide_tree() {
        let m = Monsters::built_in();
        assert_eq!(m.families.len(), 14);
        assert!(m.forms.len() >= 280, "only {} forms", m.forms.len());
        for fam in &m.families {
            assert!(m.starts(fam).len() >= 3, "{fam} has few starts");
            assert!(m.forms.iter().filter(|f| &f.family == fam).count() >= 16, "{fam} is a thin tree");
            for stage in 1..=5 {
                assert!(m.forms.iter().any(|f| &f.family == fam && f.stage == stage), "{fam} has no stage {stage}");
            }
        }
        assert!(m.aspects.len() >= 9);
    }

    #[test]
    fn every_step_is_a_real_choice() {
        let m = Monsters::built_in();
        for f in &m.forms {
            assert!(m.families.contains(&f.family), "{} in no family", f.id);
            if !f.evolves_to.is_empty() {
                assert!(f.evolves_to.len() >= 2, "{} has only one way to go", f.id);
            }
            for e in &f.evolves_to {
                let to = m.get(&e.to).unwrap_or_else(|| panic!("{} evolves into missing {}", f.id, e.to));
                assert!(to.stage > f.stage, "{} → {} doesn't go up", f.id, e.to);
                assert!(e.level > 0);
            }
            assert!(f.size_ft > 0.0);
            assert!(!f.roles.is_empty(), "{} has no roles", f.id);
        }
        for f in &m.forms {
            assert!(f.start || m.forms.iter().any(|g| g.evolves_to.iter().any(|e| e.to == f.id)), "{} can't be reached", f.id);
        }
    }

    #[test]
    fn every_start_has_many_endings_and_most_can_look_human() {
        let m = Monsters::built_in();
        let starts: Vec<&Form> = m.forms.iter().filter(|f| f.start).collect();
        for s in &starts {
            assert!(m.endings(&s.id).len() >= 2, "{} has few endings", s.id);
        }
        let human = starts.iter().filter(|s| m.endings(&s.id).iter().any(|e| e.human_form)).count();
        assert!(human * 10 >= starts.len() * 8, "only {human} of {} starts can reach a human form", starts.len());
    }

    #[test]
    fn a_slime_opens_its_first_evolutions_at_10() {
        let m = Monsters::built_in();
        assert!(m.open_at("slime", 9).is_empty());
        assert!(m.open_at("slime", 10).len() >= 2);
        let ends: Vec<&str> = m.endings("slime").iter().map(|f| f.id.as_str()).collect();
        assert!(ends.contains(&"slime-sovereign") || ends.contains(&"primordial-ooze"), "{ends:?}");
    }
}
