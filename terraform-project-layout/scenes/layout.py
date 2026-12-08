"""Scènes 2D (kit plan) du bit « Organiser un projet Terraform » (courses-terraform/terraform-project-layout).

Exemple propre au bit : une équipe qui livre un site, avec un module réseau et un module serveur, en dev et en prod.

Dessin, une sorte = un dessin :
- un dossier de modules = `layer` `n` ; un environnement = `layer` `v` ;
- un fichier de valeurs = `i` ; un state = `b` ; l'infrastructure = `g` ; une destruction = `r` ;
- ce qu'on veut faire remarquer passe en `y`.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write

# ---------- 1. modules d'un côté, environnements de l'autre
a_ents = [
    ent("a-mods", "layer", (-10, 0), (11, 10), "n", title="modules/", sub="le comment, écrit une fois"),
    ent("a-net", "node", (0, -2), (9, 2.4), "n", parent="a-mods", title="network"),
    ent("a-srv", "node", (0, 2.5), (9, 2.4), "n", parent="a-mods", title="server"),
    ent("a-envs", "layer", (10, 0), (11, 10), "v", title="environments/", sub="le combien et le où"),
    ent("a-dev", "node", (0, -2), (9, 2.4), "v", parent="a-envs", title="dev"),
    ent("a-prod", "node", (0, 2.5), (9, 2.4), "v", parent="a-envs", title="prod"),
]
step_a = {
    "id": "split", "label": "Deux dossiers", "title": "Les modules d'un côté, les environnements de l'autre",
    "body": ["Le code réutilisable et ses usages ne se mélangent pas."],
    "show": ["a-mods", "a-net", "a-srv"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Dans `modules/`, le **comment** : un réseau, un serveur, écrits une seule fois.", set=[{"id": "a-net", "tone": "y"}, {"id": "a-srv", "tone": "y"}]),
        wait(700),
        scene(say="Dans `environments/`, un dossier par environnement : **dev**, **prod**.",
              show=["a-envs", "a-dev", "a-prod"], set=[{"id": "a-net", "tone": "n"}, {"id": "a-srv", "tone": "n"}]),
        wait(600),
        scene(say="Chaque environnement **appelle** les mêmes modules.",
              link=[L("a-dev", "a-mods"), L("a-prod", "a-mods")], set=[{"id": "a-dev", "tone": "y"}, {"id": "a-prod", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 2. un environnement = un module racine
b_ents = [
    ent("b-dev", "layer", (-8, 0), (12, 11), "v", title="environments/dev", sub="un module racine"),
    ent("b-main", "node", (0, -3), (10, 2.2), "n", parent="b-dev", title="main.tf", sub="appelle les modules"),
    ent("b-prov", "node", (0, 0), (10, 2.2), "n", parent="b-dev", title="providers.tf, backend"),
    ent("b-vals", "node", (0, 3), (10, 2.2), "i", parent="b-dev", title="dev.tfvars", sub="type = t3.micro"),
    ent("b-prodv", "node", (10, 3), (9, 2.2), "i", title="prod.tfvars", sub="type = t3.small"),
    ent("b-mod", "node", (10, -3), (9, 2.2), "n", title="modules/server"),
]
step_b = {
    "id": "env", "label": "Un environnement", "title": "Un environnement, c'est un module racine",
    "body": ["On lance Terraform dans le dossier de l'environnement."],
    "show": ["b-dev", "b-main", "b-prov", "b-mod"],
    "links": [L("b-main", "b-mod")],
    "script": [
        wait(700),
        scene(say="`environments/dev` est un **module racine** : on y lance `terraform plan`.", set=[{"id": "b-main", "tone": "y"}]),
        wait(600),
        scene(say="Il déclare le provider et le **backend**, et appelle les modules.", set=[{"id": "b-main", "tone": "n"}, {"id": "b-prov", "tone": "y"}]),
        wait(600),
        scene(say="Ses **valeurs** propres sont dans un fichier : petite machine en dev…",
              show=[{"id": "b-vals", "tone": "y"}], set=[{"id": "b-prov", "tone": "n"}]),
        wait(600),
        scene(say="…plus grosse en prod : même code, autres valeurs.", show=[{"id": "b-prodv", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 3. un state par environnement
c_ents = [
    ent("c-dev", "node", (-12, -3), (8, 2.4), "v", title="environments/dev"),
    ent("c-prod", "node", (-12, 3), (8, 2.4), "v", title="environments/prod"),
    ent("c-sdev", "node", (0, -3), (8, 2.4), "b", title="state dev"),
    ent("c-sprod", "node", (0, 3), (8, 2.4), "b", title="state prod"),
    ent("c-idev", "node", (12, -3), (8, 2.4), "g", title="infra dev"),
    ent("c-iprod", "node", (12, 3), (8, 2.4), "g", title="infra prod"),
]
step_c = {
    "id": "state", "label": "Un state chacun", "title": "Un state par environnement",
    "body": ["Une erreur en dev reste en dev."],
    "show": ["c-dev", "c-prod", "c-sdev", "c-sprod", "c-idev", "c-iprod"],
    "links": [L("c-dev", "c-sdev"), L("c-prod", "c-sprod"), L("c-sdev", "c-idev"), L("c-sprod", "c-iprod")],
    "script": [
        wait(700),
        scene(say="Chaque dossier a **son** state : le backend les range sous deux noms.", set=[{"id": "c-sdev", "tone": "y"}, {"id": "c-sprod", "tone": "y"}]),
        wait(700),
        scene(say="Un `terraform destroy` lancé dans `dev`…", set=[{"id": "c-sdev", "tone": "b"}, {"id": "c-sprod", "tone": "b"}, {"id": "c-dev", "tone": "y"}]),
        send(["c-dev", "c-sdev", "c-idev"], label="destroy", explain=["Terraform lit le state de dev…", "…et ne détruit que ce qu'il contient."]),
        scene(say="…ne détruit que l'infra de dev : la prod n'est pas dans son state.", set=[{"id": "c-idev", "tone": "r"}, {"id": "c-iprod", "tone": "y"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "terraform-project-layout", "title": "Organiser un projet Terraform", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "n", "label": "module"}, {"tone": "v", "label": "environnement"},
               {"tone": "i", "label": "valeurs"}, {"tone": "b", "label": "state"}, {"tone": "g", "label": "infrastructure"}],
    "entities": a_ents + b_ents + c_ents,
    "steps": [step_a, step_b, step_c],
}
write(lesson, *outputs(HERE, "terraform-project-layout.scene.json", "terraform-project-layout"))
