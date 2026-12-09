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

# ---------- 0a / 0b. l'arbre : chaque dossier, chaque fichier, et son rôle
def tree(prefix, tone, rows, top=-6.2, gap=2.15):
    """rows : (id, niveau, nom, rôle) ; un nœud pour le nom (indenté), un pour le rôle, une flèche entre les deux."""
    ents, ids = [], []
    for i, (rid, lvl, name, role) in enumerate(rows):
        y = top + i * gap
        ents.append(ent(f"{prefix}-{rid}", "node", (-12 + 2 * lvl, y), (7, 1.8), tone, title=name))
        ents.append(ent(f"{prefix}-{rid}-r", "node", (7, y), (15, 1.8), "n", title=role))
        ids.append(rid)
    return ents, ids


def reveal(prefix, rid, say, extra=None):
    return scene(say=say, show=[f"{prefix}-{rid}", f"{prefix}-{rid}-r"] + (extra or []))


m_ents, _ = tree("m", "n", [
    ("root", 0, "modules/", "le code réutilisable, écrit une fois"),
    ("net", 1, "network/", "un module : le réseau"),
    ("main", 2, "main.tf", "les ressources du réseau"),
    ("vars", 2, "variables.tf", "ce qu'il reçoit : plages d'adresses…"),
    ("outs", 2, "outputs.tf", "ce qu'il rend : identifiants…"),
    ("srv", 1, "server/", "un module : le serveur, même structure"),
])
step_m = {
    "id": "modules", "label": "Des modules", "title": "Découper le code en modules",
    "body": ["Chaque morceau d'infrastructure dans son dossier, avec ses entrées et ses sorties."],
    "show": ["m-root", "m-root-r"], "links": [],
    "script": [
        wait(500),
        scene(set=[{"id": "m-root", "tone": "y"}], say="`modules/` range le code **réutilisable** : il ne dit ni où, ni combien."),
        wait(600),
        scene(say="Un dossier par morceau d'infrastructure : ici, le **réseau**.", show=["m-net", "m-net-r"], set=[{"id": "m-root", "tone": "n"}]),
        wait(600),
        reveal("m", "main", "`main.tf` décrit ses **ressources**."),
        wait(500),
        reveal("m", "vars", "`variables.tf` dit ce qu'il **reçoit**…"),
        wait(500),
        reveal("m", "outs", "…et `outputs.tf` ce qu'il **rend** à qui l'appelle."),
        wait(600),
        reveal("m", "srv", "Le **serveur** a son propre module, avec les mêmes trois fichiers."),
        wait(3000),
    ],
}

e_ents, _ = tree("e", "v", [
    ("root", 0, "environments/", "une configuration par environnement"),
    ("dev", 1, "dev/", "l'environnement de développement"),
    ("main", 2, "main.tf", "appelle les modules"),
    ("prov", 2, "providers.tf", "le provider et le backend de dev"),
    ("vals", 2, "dev.tfvars", "les valeurs de dev : petite machine…"),
    ("prod", 1, "prod/", "même structure, avec prod.tfvars"),
])
step_e = {
    "id": "envs", "label": "Des environnements", "title": "Gérer des environnements",
    "body": ["Un dossier par environnement, qui appelle les mêmes modules."],
    "show": ["e-root", "e-root-r"], "links": [],
    "script": [
        wait(500),
        scene(set=[{"id": "e-root", "tone": "y"}], say="`environments/` dit **où** et **combien** : un dossier par environnement."),
        wait(600),
        scene(say="**dev**, pour essayer sans risque.", show=["e-dev", "e-dev-r"], set=[{"id": "e-root", "tone": "v"}]),
        wait(500),
        reveal("e", "main", "Son `main.tf` **appelle** les modules, sans les recopier."),
        wait(500),
        reveal("e", "prov", "`providers.tf` déclare le provider, et le **backend** où vit son state."),
        wait(500),
        reveal("e", "vals", "`dev.tfvars` garde **ses valeurs**."),
        wait(600),
        reveal("e", "prod", "**prod** a la même structure : seules les valeurs changent."),
        wait(3000),
    ],
}

# ---------- 1. modules d'un côté, environnements de l'autre
a_ents = [
    ent("a-mods", "layer", (-8, 0), (9.5, 10), "n", title="modules/", sub="le comment, écrit une fois"),
    ent("a-net", "node", (0, -0.8), (8.5, 2.2), "n", parent="a-mods", title="network"),
    ent("a-srv", "node", (0, 2.4), (8.5, 2.2), "n", parent="a-mods", title="server"),
    ent("a-envs", "layer", (8, 0), (9.5, 10), "v", title="environments/", sub="le combien et le où"),
    ent("a-dev", "node", (0, -0.8), (8.5, 2.2), "v", parent="a-envs", title="dev"),
    ent("a-prod", "node", (0, 2.4), (8.5, 2.2), "v", parent="a-envs", title="prod"),
]
step_a = {
    "id": "split", "label": "Écrire une fois", "title": "Écrire une fois, jouer partout",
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

# ---------- 2. un environnement = un module racine ; prod en est un autre, pas un enfant de dev
b_ents = [
    ent("b-dev", "layer", (-10, 0.3), (12, 12), "v", title="environments/dev", sub="un module racine"),
    ent("b-main", "node", (0, -2.3), (10.5, 2.2), "n", parent="b-dev", title="main.tf", sub="appelle le module"),
    ent("b-prov", "node", (0, 0.5), (10.5, 2.2), "n", parent="b-dev", title="providers.tf", sub="provider, backend"),
    ent("b-vals", "node", (0, 3.3), (10.5, 2.2), "i", parent="b-dev", title="dev.tfvars", sub='instance_type = "t3.micro"'),
    ent("b-mod", "node", (0, -5.5), (7, 2.2), "n", title="modules/server", sub="écrit une fois"),
    ent("b-prod", "layer", (10, 0.3), (12, 12), "v", title="environments/prod", sub="un autre module racine"),
    ent("b-pmain", "node", (0, -2.3), (10.5, 2.2), "n", parent="b-prod", title="main.tf", sub="appelle le même module"),
    ent("b-pprov", "node", (0, 0.5), (10.5, 2.2), "n", parent="b-prod", title="providers.tf", sub="provider, backend"),
    ent("b-pvals", "node", (0, 3.3), (10.5, 2.2), "i", parent="b-prod", title="prod.tfvars", sub='instance_type = "t3.small"'),
]
step_b = {
    "id": "env", "label": "Un environnement", "title": "Un environnement, c'est un module racine",
    "body": ["Chaque environnement a ses propres fichiers ; aucun n'hérite de l'autre."],
    "show": ["b-dev", "b-main", "b-prov", "b-mod"],
    "links": [L("b-main", "b-mod")],
    "script": [
        wait(700),
        scene(say="`environments/dev` est un **module racine** : on y lance `terraform plan`.", set=[{"id": "b-main", "tone": "y"}]),
        wait(600),
        scene(say="Il déclare le provider et le **backend**, et appelle le module.", set=[{"id": "b-main", "tone": "n"}, {"id": "b-prov", "tone": "y"}]),
        wait(600),
        scene(say="Ses **valeurs** propres sont dans un fichier : petite machine en dev.",
              show=[{"id": "b-vals", "tone": "y"}], set=[{"id": "b-prov", "tone": "n"}]),
        wait(700),
        scene(say="`environments/prod` est **un autre** module racine, avec **ses propres** fichiers : il n'hérite pas de dev.",
              show=["b-prod", "b-pmain", "b-pprov", "b-pvals"], link=[L("b-pmain", "b-mod")], set=[{"id": "b-vals", "tone": "i"}]),
        wait(700),
        scene(say="Les deux appellent **le même module** ; seules les valeurs changent : plus grosse machine en prod.",
              set=[{"id": "b-vals", "tone": "y"}, {"id": "b-pvals", "tone": "y"}]),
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
    "body": ["Une commande lancée en dev ne touche que le state de dev."],
    "show": ["c-dev", "c-prod", "c-sdev", "c-sprod", "c-idev", "c-iprod"],
    "links": [L("c-dev", "c-sdev"), L("c-prod", "c-sprod"), L("c-sdev", "c-idev"), L("c-sprod", "c-iprod")],
    "script": [
        wait(700),
        scene(say="Chaque dossier a **son** state.", set=[{"id": "c-sdev", "tone": "y"}, {"id": "c-sprod", "tone": "y"}]),
        wait(700),
        scene(say="Un `terraform destroy` lancé dans `dev`…", set=[{"id": "c-sdev", "tone": "b"}, {"id": "c-sprod", "tone": "b"}, {"id": "c-dev", "tone": "y"}]),
        send(["c-dev", "c-sdev", "c-idev"], label="destroy", explain=["Terraform lit le state de dev…", "…et ne détruit que ce qu'il contient."]),
        scene(say="…ne détruit que l'infra de dev : la prod n'est pas dans son state.", set=[{"id": "c-idev", "tone": "r"}, {"id": "c-dev", "tone": "v"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "terraform-project-layout", "title": "Organiser un projet Terraform", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "n", "label": "module"}, {"tone": "v", "label": "environnement"},
               {"tone": "i", "label": "valeurs"}, {"tone": "b", "label": "state"}, {"tone": "g", "label": "infra"},
               {"tone": "r", "label": "détruit"}],
    "entities": m_ents + e_ents + a_ents + b_ents + c_ents,
    "steps": [step_m, step_e, step_a, step_b, step_c],
}
write(lesson, *outputs(HERE, "terraform-project-layout.scene.json", "terraform-project-layout"))
