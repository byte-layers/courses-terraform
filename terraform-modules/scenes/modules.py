"""Scènes 2D (kit plan) du bit « Les modules de Terraform » (courses-terraform/terraform-modules).

Exemple propre au bit : un module « stockage » qui crée un bucket et le règle, appelé deux fois.

Dessin, une sorte = un dessin :
- un module (un dossier) = `layer` `n` ; le module racine = `layer` `v` ;
- une entrée (variable) = `i` ; une sortie (output) = `g` ; une ressource = `b` ;
- ce qu'on veut faire remarquer passe en `y`.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write

# ---------- 1. un module, un dossier
a_ents = [
    ent("a-root", "layer", (-11, 0), (11, 9), "v", title="dossier où l'on lance terraform", sub="module racine"),
    ent("a-root-f", "node", (0, -1.5), (9, 2.4), "n", parent="a-root", title="main.tf, providers.tf"),
    ent("a-root-call", "node", (0, 2), (9, 2.4), "y", parent="a-root", title='module "photos"'),
    ent("a-mod", "layer", (10, 0), (11, 9), "n", title="modules/stockage", sub="un module"),
    ent("a-mod-f", "node", (0, -1.5), (9, 2.4), "b", parent="a-mod", title="main.tf", sub="les ressources"),
    ent("a-mod-io", "node", (0, 2), (9, 2.4), "n", parent="a-mod", title="variables.tf, outputs.tf"),
]
step_a = {
    "id": "folder", "label": "Un dossier", "title": "Un module, c'est un dossier",
    "body": ["Tout dossier de fichiers .tf est un module."],
    "show": ["a-root", "a-root-f"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Le dossier où vous lancez `terraform` est déjà un module : le **module racine**.", set=[{"id": "a-root-f", "tone": "y"}]),
        wait(700),
        scene(say="Un autre dossier de fichiers `.tf`, ici `modules/stockage`, est un **module enfant**.",
              show=["a-mod", "a-mod-f", "a-mod-io"], set=[{"id": "a-root-f", "tone": "n"}]),
        wait(700),
        scene(say="Le module racine l'**appelle** par un bloc `module` : ses ressources entrent dans le plan.",
              show=["a-root-call"], link=[L("a-root-call", "a-mod")]),
        wait(3000),
    ],
}

# ---------- 2. ce qui entre, ce qui sort
b_ents = [
    ent("b-in1", "node", (-13, -3), (7.5, 2.4), "i", title="name", sub="variable"),
    ent("b-in2", "node", (-13, 1.5), (7.5, 2.4), "i", title="versioning", sub="variable"),
    ent("b-mod", "layer", (0, -0.75), (11, 8), "n", title="modules/stockage"),
    ent("b-res1", "node", (0, -1.5), (9, 2.4), "b", parent="b-mod", title="aws_s3_bucket"),
    ent("b-res2", "node", (0, 2), (9, 2.4), "b", parent="b-mod", title="aws_s3_bucket_versioning"),
    ent("b-out", "node", (13, -0.75), (7.5, 2.4), "g", title="arn", sub="output"),
]
step_b = {
    "id": "io", "label": "Entrées, sorties", "title": "Des variables en entrée, des outputs en sortie",
    "body": ["Un module ne voit que ce qu'on lui passe."],
    "show": ["b-mod", "b-res1", "b-res2"],
    "links": [L("b-res1", "b-res2")],
    "script": [
        wait(700),
        scene(say="Le module crée ses ressources, sans rien savoir de qui l'appelle.", set=[{"id": "b-res1", "tone": "y"}, {"id": "b-res2", "tone": "y"}]),
        wait(600),
        scene(say="Ce qui change d'un appel à l'autre entre par ses **variables**.", show=[{"id": "b-in1", "tone": "y"}, {"id": "b-in2", "tone": "y"}],
              link=[L("b-in1", "b-res1"), L("b-in2", "b-res2")], set=[{"id": "b-res1", "tone": "b"}, {"id": "b-res2", "tone": "b"}]),
        wait(700),
        scene(say="Ce que l'appelant doit connaître sort par ses **outputs** ; le reste reste caché.", show=[{"id": "b-out", "tone": "y"}],
              link=[L("b-res1", "b-out")], set=[{"id": "b-in1", "tone": "i"}, {"id": "b-in2", "tone": "i"}]),
        wait(3000),
    ],
}

# ---------- 3. appeler, deux fois
c_ents = [
    ent("c-root", "layer", (-10, 0), (12, 10), "v", title="module racine"),
    ent("c-call1", "node", (0, -2), (10, 2.6), "n", parent="c-root", title='module "photos"', sub='name = "photos"'),
    ent("c-call2", "node", (0, 2.5), (10, 2.6), "n", parent="c-root", title='module "factures"', sub='name = "factures"'),
    ent("c-mod", "node", (5, 0), (8, 2.6), "n", title="modules/stockage", sub="écrit une fois"),
    ent("c-b1", "node", (15, -2.5), (7, 2.4), "b", title="bucket photos"),
    ent("c-b2", "node", (15, 2.5), (7, 2.4), "b", title="bucket factures"),
]
step_c = {
    "id": "call", "label": "Appeler", "title": "Un module écrit une fois, appelé deux fois",
    "body": ["Chaque appel est une copie indépendante."],
    "show": ["c-root", "c-call1", "c-mod"],
    "links": [L("c-call1", "c-mod")],
    "script": [
        wait(700),
        scene(say="Un bloc `module` donne une `source`, le chemin du dossier, et une valeur par variable.",
              show=["c-b1"], link=[L("c-mod", "c-b1")], set=[{"id": "c-call1", "tone": "y"}]),
        send(["c-call1", "c-mod", "c-b1"], label="apply", explain=["L'appel photos passe ses valeurs…", "…le module crée un bucket photos."]),
        scene(say="Un **second appel** du même module, avec d'autres valeurs : un second bucket, sans recopier de code.",
              show=[{"id": "c-call2", "tone": "y"}, "c-b2"], link=[L("c-call2", "c-mod"), L("c-mod", "c-b2")], set=[{"id": "c-call1", "tone": "n"}]),
        wait(800),
        scene(say="Dans le state, chaque copie a son adresse : `module.photos…` et `module.factures…`.",
              set=[{"id": "c-call2", "tone": "n"}, {"id": "c-b1", "tone": "y"}, {"id": "c-b2", "tone": "y"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "terraform-modules", "title": "Les modules de Terraform", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "module racine"}, {"tone": "n", "label": "module, appel"},
               {"tone": "i", "label": "variable"}, {"tone": "b", "label": "ressource"}, {"tone": "g", "label": "output"}],
    "entities": a_ents + b_ents + c_ents,
    "steps": [step_a, step_b, step_c],
}
write(lesson, *outputs(HERE, "terraform-modules.scene.json", "terraform-modules"))
