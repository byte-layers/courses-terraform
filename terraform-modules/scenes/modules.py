"""Scènes 2D (kit plan) du bit « Les modules de Terraform » (courses-terraform/terraform-modules).

Exemple propre au bit : un module « fichier » qui écrit une page d'un petit site (provider local), appelé deux fois.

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

# ---------- 1. un module, c'est un dossier
a_ents = [
    ent("a-root", "layer", (-8.5, 0), (11, 11), "v", title="où l'on lance terraform", sub="module racine"),
    ent("a-root-f", "node", (0, -0.5), (10, 2.4), "n", parent="a-root", title="main.tf"),
    ent("a-root-call", "node", (0, 3), (10, 2.4), "n", parent="a-root", title='module "fichier_accueil"'),
    ent("a-mod", "layer", (8.5, 0), (9.5, 11), "n", title="modules/fichier", sub="un module enfant"),
    ent("a-mod-f", "node", (0, -0.5), (8, 2.4), "b", parent="a-mod", title="main.tf", sub="la ressource"),
    ent("a-mod-io", "node", (0, 3), (8, 2.4), "n", parent="a-mod", title="variables.tf, outputs.tf"),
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
        scene(say="Un autre dossier de fichiers `.tf`, ici `modules/fichier`, est un **module enfant**.",
              show=["a-mod", "a-mod-f", "a-mod-io"], set=[{"id": "a-root-f", "tone": "n"}]),
        wait(700),
        scene(say="Le module racine l'**appelle** par un bloc `module` : sa ressource entre dans le plan.",
              show=[{"id": "a-root-call", "tone": "y"}], link=[L("a-root-call", "a-mod")]),
        wait(3000),
    ],
}

# ---------- 2. ce qui entre, ce qui sort
b_ents = [
    ent("b-in1", "node", (-12, -1.5), (7, 2.4), "i", title="nom", sub="variable, obligatoire"),
    ent("b-in2", "node", (-12, 2.5), (7, 2.4), "i", title="texte", sub="variable, par défaut"),
    ent("b-mod", "layer", (0, 0.5), (10, 8), "n", title="modules/fichier"),
    ent("b-res", "node", (0, 1), (8.5, 2.6), "b", parent="b-mod", title='local_file "page"', sub="écrit <nom>.txt"),
    ent("b-out", "node", (12, 0.5), (7, 2.4), "g", title="chemin", sub="output"),
]
step_b = {
    "id": "io", "label": "Entrées, sorties", "title": "Des variables en entrée, des outputs en sortie",
    "body": ["Un module ne voit que ce qu'on lui passe."],
    "show": ["b-mod", "b-res"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Le module écrit une page, sans rien savoir de qui l'appelle.", set=[{"id": "b-res", "tone": "y"}]),
        wait(600),
        scene(say="Le nom et le texte de la page entrent par ses **variables**.",
              show=[{"id": "b-in1", "tone": "y"}, {"id": "b-in2", "tone": "y"}],
              link=[L("b-in1", "b-res"), L("b-in2", "b-res")], set=[{"id": "b-res", "tone": "b"}]),
        wait(700),
        scene(say="Le chemin du fichier sort par un **output** ; le reste reste caché dans le module.",
              show=["b-out"], link=[L("b-res", "b-out")],
              set=[{"id": "b-in1", "tone": "i"}, {"id": "b-in2", "tone": "i"}]),
        wait(3000),
    ],
}

# ---------- 3. appeler, deux fois
c_ents = [
    ent("c-root", "layer", (-10.5, 0.5), (11, 11), "v", title="module racine"),
    ent("c-call1", "node", (0, -0.5), (10, 2.6), "n", parent="c-root", title='module "fichier_accueil"', sub='nom = "accueil"'),
    ent("c-call2", "node", (0, 3), (10, 2.6), "n", parent="c-root", title='module "fichier_contact"', sub='nom = "contact"'),
    ent("c-mod", "node", (1.5, 0.5), (7.5, 2.6), "n", title="modules/fichier", sub="écrit une fois"),
    ent("c-b1", "node", (11.5, -2), (7, 2.4), "b", title="accueil.txt"),
    ent("c-b2", "node", (11.5, 3), (7, 2.4), "b", title="contact.txt"),
]
step_c = {
    "id": "call", "label": "Appeler", "title": "Un module écrit une fois, appelé deux fois",
    "body": ["Chaque appel a sa propre ressource."],
    "show": ["c-root", "c-call1", "c-mod"],
    "links": [L("c-call1", "c-mod")],
    "script": [
        wait(700),
        scene(say="Un bloc `module` donne une `source`, le chemin du dossier, et une valeur par variable.",
              show=["c-b1"], link=[L("c-mod", "c-b1")], set=[{"id": "c-call1", "tone": "y"}]),
        send(["c-call1", "c-mod", "c-b1"], label="apply", explain=["L'appel fichier_accueil passe ses valeurs…", "…le module écrit accueil.txt."]),
        scene(say="Un **second appel** du même module, avec un autre nom : un second fichier, sans recopier de code.",
              show=[{"id": "c-call2", "tone": "y"}, "c-b2"], link=[L("c-call2", "c-mod"), L("c-mod", "c-b2")],
              set=[{"id": "c-call1", "tone": "n"}]),
        wait(800),
        scene(say="Chaque appel a ses propres ressources : `accueil.txt` d'un côté, `contact.txt` de l'autre.",
              set=[{"id": "c-call2", "tone": "n"}, {"id": "c-b1", "tone": "y"}, {"id": "c-b2", "tone": "y"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "terraform-modules", "title": "Les modules de Terraform", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "module racine"}, {"tone": "n", "label": "module, appel"},
               {"tone": "i", "label": "variable"}, {"tone": "b", "label": "ressource"}, {"tone": "g", "label": "output"},
               {"tone": "y", "label": "à regarder"}],
    "entities": a_ents + b_ents + c_ents,
    "steps": [step_a, step_b, step_c],
}
write(lesson, *outputs(HERE, "terraform-modules.scene.json", "terraform-modules"))
