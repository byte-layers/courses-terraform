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

# ---------- 3. les familles de backends
c_ents = [
    ent("c-tf", "node", (0, -6), (12, 2.6), "n", title='backend "<type>" { }', sub="le type choisit le backend : http, s3, gcs…"),
    ent("c-code", "layer", (-11, 2.5), (10, 10), "v", title="dans la plateforme de code"),
    ent("c-http", "node", (0, 1), (9, 2.6), "b", parent="c-code", title="http : GitLab", sub="verrou par l'API de GitLab"),
    ent("c-cloud", "layer", (0, 2.5), (10, 10), "g", title="dans le stockage d'un cloud"),
    ent("c-s3", "node", (0, -1.4), (9, 2.2), "b", parent="c-cloud", title="s3 : AWS, MinIO…", sub="fichier de verrou"),
    ent("c-az", "node", (0, 1.1), (9, 2.2), "b", parent="c-cloud", title="azurerm : Azure Blob", sub="bail sur le blob"),
    ent("c-gcs", "node", (0, 3.6), (9, 2.2), "b", parent="c-cloud", title="gcs : Google Cloud", sub="fichier de verrou"),
    ent("c-hcp", "layer", (11, 2.5), (10, 10), "n", title="un service dédié"),
    ent("c-tfc", "node", (0, 1), (9, 2.6), "b", parent="c-hcp", title="cloud : HCP Terraform", sub="se déclare par un bloc cloud { }"),
]
step_c = {
    "id": "families", "label": "Les familles", "title": "Où ranger le state : trois familles de backends",
    "body": ["Le type du bloc backend choisit le backend ; les backends se rangent en trois familles."],
    "show": ["c-tf"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Le **type** écrit dans le bloc `backend`, `http`, `s3`…, choisit le backend, donc **où** vit le state.", set=[{"id": "c-tf", "tone": "y"}]),
        wait(600),
        scene(say="Dans la **plateforme de code** : GitLab range les states de chaque projet.",
              show=["c-code", "c-http"], link=[L("c-tf", "c-code")], set=[{"id": "c-tf", "tone": "n"}]),
        wait(700),
        scene(say="Dans le **stockage d'un cloud** : un bucket ou un conteneur, avec son verrou.",
              show=["c-cloud", "c-s3", "c-az", "c-gcs"], link=[L("c-tf", "c-cloud")]),
        wait(700),
        scene(say="Ou un **service dédié** : HCP Terraform range le state et lance aussi les plans.",
              show=["c-hcp", "c-tfc"], link=[L("c-tf", "c-hcp")]),
        wait(700),
        scene(say="On prend souvent celui de la plateforme déjà là : le code est dans GitLab, le state aussi.",
              set=[{"id": "c-http", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 4a. pas de variable dans le bloc backend
n_ents = [
    ent("n-code", "node", (-11, 0), (10, 3), "n", title="bucket = var.nom", sub="dans le bloc backend"),
    ent("n-init", "node", (2, 0), (9, 3), "n", title="terraform init", sub="lit le backend en premier"),
    ent("n-err", "node", (13.5, 0), (8, 3), "r", title="Error:", sub="Variables not allowed"),
    ent("n-vars", "node", (2, 5.5), (9, 2.6), "n", title="les variables", sub="lues après : trop tard"),
]
step_n = {
    "id": "novar", "label": "Pas de variable", "title": "Pas de variable dans le bloc backend",
    "body": ["terraform init lit le backend avant de connaître les variables."],
    "show": ["n-code"],
    "links": [],
    "script": [
        wait(700),
        scene(say="On voudrait choisir le bucket par une variable…", set=[{"id": "n-code", "tone": "y"}]),
        wait(600),
        scene(say="…mais `terraform init` lit le bloc backend **en premier**.", show=[{"id": "n-init", "tone": "y"}],
              link=[L("n-code", "n-init")], set=[{"id": "n-code", "tone": "n"}]),
        wait(600),
        scene(say="`var.nom` n'existe pas encore : l'init s'arrête, **Variables not allowed**.", show=["n-err"],
              link=[L("n-init", "n-err")], set=[{"id": "n-init", "tone": "n"}]),
        wait(700),
        scene(say="Les variables ne sont lues qu'**après** : trop tard pour le backend.", show=[{"id": "n-vars", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 4b. la configuration partielle
d_ents = [
    ent("d-code", "node", (-11, -3), (10, 3), "n", title='backend "s3" { }', sub="providers.tf : le verrou seulement"),
    ent("d-hcl", "node", (-11, 3), (10, 3), "n", title="backend.hcl", sub='bucket = "equipe-state"'),
    ent("d-init", "node", (2, 0), (9, 3), "n", title="terraform init", sub="-backend-config=backend.hcl"),
    ent("d-be", "node", (13.5, 0), (8, 3), "b", title="backend complet", sub="bloc + fichier"),
]
step_d = {
    "id": "partial", "label": "Configuration partielle", "title": "Compléter le bloc à l'init",
    "body": ["Le bloc reste vide ; un fichier donné à l'init le complète."],
    "show": ["d-code"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Dans le code, le bloc `backend` ne garde que ce qui ne change pas.", set=[{"id": "d-code", "tone": "y"}]),
        wait(600),
        scene(say="Ses réglages vont dans un fichier à part, `backend.hcl`.", show=[{"id": "d-hcl", "tone": "y"}],
              set=[{"id": "d-code", "tone": "n"}]),
        wait(600),
        scene(say="`terraform init -backend-config=backend.hcl` **assemble** les deux.",
              show=["d-init", {"id": "d-be", "tone": "y"}], link=[L("d-code", "d-init"), L("d-hcl", "d-init"), L("d-init", "d-be")],
              set=[{"id": "d-hcl", "tone": "n"}]),
        wait(3000),
    ],
}

# ---------- 5. un backend, plusieurs states
e_ents = [
    ent("e-rec", "node", (-11, -2.5), (9, 2.8), "v", title="recette", sub="backend.hcl : …/recette"),
    ent("e-prod", "node", (-11, 3), (9, 2.8), "v", title="production", sub="backend.hcl : …/production"),
    ent("e-be", "layer", (7, 0.25), (12, 10), "n", title="un backend distant"),
    ent("e-s1", "node", (0, -0.6), (10, 2.6), "b", parent="e-be", title="state recette"),
    ent("e-s2", "node", (0, 2.9), (10, 2.6), "b", parent="e-be", title="state production"),
]
step_e = {
    "id": "states", "label": "Plusieurs states", "title": "Un backend, plusieurs states",
    "body": ["Chaque environnement a son state, sous son propre nom."],
    "show": ["e-be", "e-rec"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Le **backend** est l'endroit ; le **state** est ce qui y est rangé.", set=[{"id": "e-be", "tone": "y"}]),
        wait(600),
        scene(say="La recette range son state sous **son nom**.", show=[{"id": "e-s1", "tone": "y"}], link=[L("e-rec", "e-s1")], set=[{"id": "e-be", "tone": "n"}]),
        wait(600),
        scene(say="La production, dans le **même** backend, sous un autre nom.", show=["e-prod", {"id": "e-s2", "tone": "y"}],
              link=[L("e-prod", "e-s2")], set=[{"id": "e-s1", "tone": "b"}]),
        wait(700),
        scene(say="Un `destroy` de la recette ne lit que **son** state : la production n'y est pas.",
              set=[{"id": "e-s2", "tone": "b"}, {"id": "e-rec", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 6. les secrets hors des fichiers
f_ents = [
    ent("f-git", "layer", (-12, 0.5), (10, 11), "n", title="dans Git", sub="versionné, lisible par l'équipe"),
    ent("f-code", "node", (0, -0.2), (8.5, 2.4), "n", parent="f-git", title="providers.tf"),
    ent("f-hcl", "node", (0, 3.2), (8.5, 2.6), "n", parent="f-git", title="backend.hcl", sub="adresses, noms"),
    ent("f-out", "layer", (1, -3.5), (11, 6.5), "v", title="hors de Git", sub="votre terminal, ou la CI"),
    ent("f-env", "node", (0, 0.9), (9.5, 2.6), "n", parent="f-out", title="TF_HTTP_PASSWORD", sub="variable d'environnement : le jeton"),
    ent("f-init", "node", (1, 4.5), (8, 2.6), "n", title="terraform init"),
    ent("f-be", "layer", (13, 4.5), (9, 6), "n", title="dans le backend"),
    ent("f-state", "node", (0, 0.8), (7.5, 2.6), "b", parent="f-be", title="state", sub="mots de passe des ressources"),
]
step_f = {
    "id": "secrets", "label": "Les secrets", "title": "Les secrets restent hors des fichiers",
    "body": ["Le fichier de backend se versionne ; le jeton, jamais."],
    "show": ["f-git", "f-code", "f-hcl"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Le code et `backend.hcl` vont dans Git : **aucun secret** dedans.", set=[{"id": "f-hcl", "tone": "y"}]),
        wait(600),
        scene(say="Le jeton reste **hors de Git** : une variable d'environnement, dans votre terminal ou dans la CI.",
              show=["f-out", {"id": "f-env", "tone": "y"}], set=[{"id": "f-hcl", "tone": "n"}]),
        wait(700),
        scene(say="`terraform init` réunit `backend.hcl` et le jeton au moment de s'exécuter.",
              show=["f-init"], link=[L("f-hcl", "f-init"), L("f-env", "f-init")], set=[{"id": "f-env", "tone": "n"}]),
        wait(700),
        scene(say="Le **state** ne contient pas le jeton, mais les valeurs des ressources créées, **secrets compris** : le mot de passe d'une base de données, par exemple.",
              show=["f-be", {"id": "f-state", "tone": "y"}], link=[L("f-init", "f-state")]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "terraform-remote-backend", "title": "Le state partagé", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "qui applique"}, {"tone": "b", "label": "state"},
               {"tone": "i", "label": "verrou"}, {"tone": "g", "label": "infrastructure"}, {"tone": "r", "label": "conflit"}],
    "entities": a_ents + b_ents + c_ents + n_ents + d_ents + e_ents + f_ents,
    "steps": [step_a, step_b, step_c, step_n, step_d, step_e, step_f],
}
write(lesson, *outputs(HERE, "terraform-remote-backend.scene.json", "terraform-remote-backend"))
