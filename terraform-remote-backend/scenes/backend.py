"""Scènes 2D (kit plan) du bit « Le state partagé : les backends distants » (courses-terraform/terraform-remote-backend).

Exemple propre au bit : deux personnes, Alice et Karim, et un pipeline de CI, qui gèrent la même infrastructure.

Dessin, une sorte = un dessin :
- une personne ou un pipeline = `v` ; un state = `b` ; l'infrastructure = `g` ;
- un conflit, un doublon, un refus = `r` ; un verrou posé = `i` ; ce qu'on veut faire remarquer passe en `y`.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write

# ---------- 1. le state local
a_ents = [
    ent("a-alice", "layer", (-11, -3.5), (10, 7), "n", title="poste d'Alice"),
    ent("a-alice-st", "node", (0, 1), (8, 2.6), "b", parent="a-alice", title="terraform.tfstate", sub="3 ressources"),
    ent("a-karim", "layer", (-11, 5.5), (10, 7), "n", title="poste de Karim"),
    ent("a-karim-st", "node", (0, 1), (8, 2.6), "b", parent="a-karim", title="terraform.tfstate", sub="vide"),
    ent("a-infra", "node", (10, 1), (9, 3.4), "g", title="infrastructure", sub="3 ressources"),
    ent("a-dup", "node", (10, 6.5), (9, 2.6), "r", title="doublon", sub="3 ressources de plus"),
]
step_a = {
    "id": "local", "label": "State local", "title": "Chacun son state, chacun sa vérité",
    "body": ["Un state sur un poste ne se partage pas."],
    "show": ["a-alice", "a-alice-st", "a-infra"],
    "links": [L("a-alice-st", "a-infra")],
    "script": [
        wait(700),
        scene(say="Alice a créé l'infrastructure : son **state** la connaît.", set=[{"id": "a-alice-st", "tone": "y"}]),
        wait(600),
        scene(say="Karim clone le code. Le state, lui, est resté sur le poste d'Alice.", show=["a-karim", "a-karim-st"],
              set=[{"id": "a-alice-st", "tone": "b"}]),
        wait(700),
        scene(say="Pour Karim, rien n'existe : son plan veut **tout créer**.", set=[{"id": "a-karim-st", "tone": "y"}]),
        wait(600),
        scene(say="S'il applique, il crée un **doublon**, ou se heurte à des noms déjà pris.", show=["a-dup"],
              link=[L("a-karim-st", "a-dup")], set=[{"id": "a-karim-st", "tone": "r"}]),
        wait(3000),
    ],
}

# ---------- 2. le backend distant
b_ents = [
    ent("b-alice", "node", (-12, -5), (7.5, 2.6), "v", title="Alice"),
    ent("b-karim", "node", (-12, 0), (7.5, 2.6), "v", title="Karim"),
    ent("b-ci", "node", (-12, 5), (7.5, 2.6), "v", title="pipeline de CI"),
    ent("b-state", "node", (0, 0), (9, 3.4), "b", title="backend distant", sub="un seul state",
        detail="Le state vit sur un service partagé : GitLab, un bucket S3… Tout le monde lit et écrit **le même**."),
    ent("b-infra", "node", (12, 0), (8, 3.4), "g", title="infrastructure"),
]
step_b = {
    "id": "remote", "label": "Backend distant", "title": "Un state partagé, et un verrou",
    "body": ["Le state quitte les postes pour un service partagé."],
    "show": ["b-alice", "b-karim", "b-ci", "b-state", "b-infra"],
    "links": [L("b-alice", "b-state"), L("b-karim", "b-state"), L("b-ci", "b-state"), L("b-state", "b-infra")],
    "script": [
        wait(700),
        scene(say="Alice, Karim et le pipeline lisent **le même state** : chacun voit l'infrastructure.", set=[{"id": "b-state", "tone": "y"}]),
        wait(700),
        scene(say="Alice lance un apply : le backend pose un **verrou**.", set=[{"id": "b-state", "tone": "i", "sub": "verrouillé par Alice"}, {"id": "b-alice", "tone": "y"}]),
        send(["b-alice", "b-state", "b-infra"], label="apply", explain=["Alice tient le verrou…", "…et applique ses changements."]),
        scene(say="Karim lance un apply au même moment : **refusé**, le state est verrouillé.", set=[{"id": "b-karim", "tone": "r"}]),
        wait(800),
        scene(say="L'apply d'Alice fini, le verrou est levé : Karim relance, sur un state à jour.",
              set=[{"id": "b-state", "tone": "b", "sub": "un seul state"}, {"id": "b-alice", "tone": "v"}, {"id": "b-karim", "tone": "y"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "terraform-remote-backend", "title": "Le state partagé", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "qui applique"}, {"tone": "b", "label": "state"},
               {"tone": "i", "label": "verrou"}, {"tone": "g", "label": "infrastructure"}, {"tone": "r", "label": "conflit"}],
    "entities": a_ents + b_ents,
    "steps": [step_a, step_b],
}
write(lesson, *outputs(HERE, "terraform-remote-backend.scene.json", "terraform-remote-backend"))
