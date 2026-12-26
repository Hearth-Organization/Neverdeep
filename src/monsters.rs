//! Every monster you can start as or evolve into (data/monsters.json, written by tools/make_monsters.py): 14
//! families, each 12 to 20 stages deep (a new stage every 5 levels) and made of lineages (tracks); every evolution is
//! a choice of 2 or 3 (keep to your lineage or cross to another that shares a role; some need a deed), and every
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
    /// 1: a start; up to the family's depth (12 to 20).
    pub stage: u32,
    /// Its lineage in the family (Jelly, Acid, Metal, ...).
    pub track: String,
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
    fn every_family_is_10_to_20_stages_deep() {
        let m = Monsters::built_in();
        assert_eq!(m.families.len(), 14);
        assert!(m.forms.len() >= 1000, "only {} forms", m.forms.len());
        for fam in &m.families {
            assert!(m.starts(fam).len() >= 3, "{fam} has few starts");
            let deepest = m.forms.iter().filter(|f| &f.family == fam).map(|f| f.stage).max().unwrap_or(0);
            assert!((10..=20).contains(&deepest), "{fam} is {deepest} stages deep");
        }
        assert!(m.aspects.len() >= 9);
    }

    #[test]
    fn every_evolution_is_a_choice_of_2_or_3() {
        let m = Monsters::built_in();
        for f in &m.forms {
            assert!(m.families.contains(&f.family), "{} in no family", f.id);
            if !f.evolves_to.is_empty() {
                assert!((2..=3).contains(&f.evolves_to.len()), "{} has {} choices", f.id, f.evolves_to.len());
            }
            for e in &f.evolves_to {
                let to = m.get(&e.to).unwrap_or_else(|| panic!("{} evolves into missing {}", f.id, e.to));
                assert_eq!(to.stage, f.stage + 1, "{} → {} skips a stage", f.id, e.to);
                assert_eq!(e.level, 5 * (to.stage - 1));
            }
            assert!(f.size_ft > 0.0);
            assert!(!f.roles.is_empty(), "{} has no roles", f.id);
        }
        for f in &m.forms {
            assert!(f.start || m.forms.iter().any(|g| g.evolves_to.iter().any(|e| e.to == f.id)), "{} can't be reached", f.id);
        }
    }

    #[test]
    fn every_start_goes_10_or_more_evolutions_deep_and_most_can_look_human() {
        let m = Monsters::built_in();
        let starts: Vec<&Form> = m.forms.iter().filter(|f| f.start).collect();
        for s in &starts {
            let deepest = m.endings(&s.id).iter().map(|f| f.stage).max().unwrap_or(0);
            assert!(deepest >= 11, "{} only reaches stage {deepest}", s.id);
        }
        let human = starts.iter().filter(|s| {
            let mut seen = std::collections::HashSet::new();
            let mut todo = vec![s.id.as_str()];
            let mut any = false;
            while let Some(i) = todo.pop() {
                if !seen.insert(i) {
                    continue;
                }
                let f = m.get(i).unwrap();
                any |= f.human_form;
                todo.extend(f.evolves_to.iter().map(|e| e.to.as_str()));
            }
            any
        });
        assert!(human.count() * 10 >= starts.len() * 8);
    }

    #[test]
    fn every_form_has_its_own_name() {
        let m = Monsters::built_in();
        let mut seen = std::collections::HashSet::new();
        for f in &m.forms {
            assert!(seen.insert(f.name.as_str()), "{} is used twice", f.name);
        }
        // a slime stays a slime (the owner, Dec 25 2026: "Why would slime turn to glass or clockwork?"), a skeleton one of the undead
        for f in m.forms.iter().filter(|f| f.family == "ooze" || f.family == "undead") {
            assert!(f.evolves_to.iter().all(|e| m.get(&e.to).unwrap().family == f.family), "{}", f.name);
        }
        // a wolf never turns into a bat (the owner, Dec 19 2026)
        for f in m.forms.iter().filter(|f| f.family == "beasts" && (f.track == "Pack" || f.track == "Kin")) {
            for e in &f.evolves_to {
                let to = m.get(&e.to).unwrap();
                assert!(to.track == "Pack" || to.track == "Kin", "{} → {}", f.name, to.name);
            }
        }
    }

    #[test]
    fn a_slime_opens_its_first_evolutions_at_5_and_goes_20_deep() {
        let m = Monsters::built_in();
        assert!(m.open_at("slime", 4).is_empty());
        assert!(m.open_at("slime", 5).len() >= 2);
        assert!(m.endings("slime").iter().any(|f| f.stage == 20));
    }
}
