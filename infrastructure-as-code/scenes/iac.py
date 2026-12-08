"""Scènes 2D (kit plan) du bit « L'infrastructure as code et Terraform » (courses-terraform/infrastructure-as-code).

Exemple propre au bit : une équipe qui a besoin de deux serveurs web et d'un réseau chez un fournisseur.

Dessin, une sorte = un dessin :
- ce qui est écrit (script, fichier .tf) = `v` ; l'outil (Terraform, providers) = `b` ;
- ce qui existe chez le fournisseur = `g` ; une erreur ou un doublon = `r` ;
- ce qu'on veut faire remarquer passe en `y` le temps d'un temps.
Kit plan : x vers la droite, y vers le bas, unités de 28 px ; un enfant (in) est relatif au centre du parent.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write

# ---------- 1. impératif contre déclaratif
d_ents = [
    ent("d-script", "node", (-11, -4), (9, 3), "v", title="script.sh", sub="les étapes",
        detail="Un script **impératif** : « crée un serveur, puis un deuxième, puis un réseau ». Il dit **comment** faire."),
    ent("d-file", "node", (-11, 4), (9, 3), "v", title="main.tf", sub="l'état voulu",
        detail="Un fichier **déclaratif** : « il doit exister deux serveurs et un réseau ». Il dit **quoi** obtenir."),
    ent("d-tool", "node", (0, 4), (7, 3), "b", title="Terraform", sub="calcule l'écart"),
    ent("d-cloud", "layer", (11, 0), (10, 13), "n", title="fournisseur", sub="ce qui existe"),
    ent("d-s1", "node", (0, -3.5), (8, 2.4), "g", parent="d-cloud", title="serveur 1"),
    ent("d-s2", "node", (0, -0.5), (8, 2.4), "g", parent="d-cloud", title="serveur 2"),
    ent("d-net", "node", (0, 2.5), (8, 2.4), "g", parent="d-cloud", title="réseau"),
    ent("d-s3", "node", (0, 5.2), (8, 2.4), "r", parent="d-cloud", title="serveurs 3 et 4 ?", sub="doublons"),
]
step_d = {
    "id": "declare", "label": "Déclarer", "title": "Dire comment, ou dire quoi",
    "body": ["Le même besoin, écrit de deux façons."],
    "show": ["d-script", "d-cloud"],
    "links": [L("d-script", "d-cloud")],
    "script": [
        wait(700),
        scene(say="Un script **impératif** enchaîne des étapes : créer, créer, créer.", show=["d-s1", "d-s2", "d-net"],
              set=[{"id": "d-script", "tone": "y"}]),
        wait(700),
        scene(say="Relancé, il **refait** les étapes : deux serveurs de trop, ou une erreur.", show=["d-s3"],
              set=[{"id": "d-script", "tone": "v"}]),
        wait(900),
        scene(say="Un fichier **déclaratif** décrit l'**état voulu** : deux serveurs et un réseau.", ms=900,
              hide=["d-s3"], unlink=[{"from": "d-script", "to": "d-cloud"}], show=["d-file", "d-tool"],
              link=[L("d-file", "d-tool"), L("d-tool", "d-cloud")]),
        send(["d-file", "d-tool", "d-cloud"], label="appliquer", explain=[
            "Terraform lit l'état voulu…",
            "…le compare à ce qui existe, et ne fait que la **différence** : ici, rien."]),
        scene(say="Relancé dix fois, il donne le même résultat : il est **idempotent**.", set=[{"id": "d-cloud", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 2. un langage, des providers
P = [("p-docker", "docker", "Docker sur un poste : images, conteneurs, réseaux, volumes."),
     ("p-aws", "aws", "Amazon Web Services : machines, réseaux, bases, stockage."),
     ("p-gitlab", "gitlab", "GitLab : groupes, projets, variables de CI, membres."),
     ("p-local", "local", "Des fichiers sur le poste, sans API : utile pour apprendre.")]
p_ents = [
    ent("p-file", "node", (-12, 0), (7, 3), "v", title="main.tf", sub="en HCL",
        detail="Le code Terraform s'écrit en **HCL**, un langage de configuration lisible, le même pour tous les fournisseurs."),
    ent("p-core", "node", (-3, 0), (6.5, 3), "b", title="Terraform", sub="le moteur"),
]
for k, (i, t, d) in enumerate(P):
    p_ents.append(ent(i, "node", (6, -5.4 + 3.6 * k), (6, 2.6), "b", title=t, sub="provider", detail=d))
    p_ents.append(ent(i + "-api", "node", (13.5, -5.4 + 3.6 * k), (5.5, 2.6), "g", title=("fichiers" if t == "local" else "API " + t)))
step_p = {
    "id": "providers", "label": "Providers", "title": "Un moteur, des providers",
    "body": ["Terraform ne connaît aucun fournisseur : ses providers, si."],
    "show": ["p-file", "p-core"],
    "links": [L("p-file", "p-core")],
    "script": [
        wait(700),
        scene(say="Le fichier est écrit en **HCL**, lu par le moteur de Terraform.", set=[{"id": "p-file", "tone": "y"}]),
        wait(600),
        scene(say="Le moteur délègue à des **providers** : un par fournisseur ou par outil.", ms=900,
              show=[i for i, _, _ in P], link=[L("p-core", i) for i, _, _ in P], set=[{"id": "p-file", "tone": "v"}]),
        wait(600),
        scene(say="Chaque provider parle à l'**API** de son fournisseur.", show=[i + "-api" for i, _, _ in P],
              link=[L(i, i + "-api") for i, _, _ in P]),
        send(["p-file", "p-core", "p-docker", "p-docker-api"], label="créer", explain=[
            "Le moteur lit les blocs du fichier…", "…confie les ressources docker au provider docker…",
            "…qui appelle l'API de Docker."]),
        scene(say="Changer de fournisseur, c'est changer de provider et de ressources ; le langage et le cycle restent.",
              set=[{"id": "p-core", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 4. le cycle
C = [("c-write", "écrire", "v", (-12, 0), "Écrire ou modifier les fichiers `.tf`."),
     ("c-init", "init", "b", (-4, -4.5), "`terraform init` télécharge providers et modules, et branche le backend. À refaire quand l'un d'eux change."),
     ("c-plan", "plan", "b", (4, -4.5), "`terraform plan` calcule ce qui va changer, sans rien toucher."),
     ("c-apply", "apply", "b", (12, 0), "`terraform apply` refait le plan, demande `yes`, puis applique."),
     ("c-real", "infrastructure", "g", (4, 4.5), "Ce qui existe chez le fournisseur, conforme aux fichiers."),
     ("c-destroy", "destroy", "r", (-4, 4.5), "`terraform destroy` supprime tout ce que la configuration a créé.")]
c_ents = [ent(i, "node", at, (6.5, 2.8), tone, title=t, detail=d) for i, t, tone, at, d in C]
step_c = {
    "id": "cycle", "label": "Cycle", "title": "Écrire, init, plan, apply",
    "body": ["Le même cycle, pour tout changement."],
    "show": ["c-write"],
    "script": [
        wait(700),
        scene(say="On **écrit** l'état voulu dans des fichiers.", set=[{"id": "c-write", "tone": "y"}]),
        scene(say="**init** prépare le dossier : il télécharge les providers.", show=["c-init"], link=[L("c-write", "c-init")],
              set=[{"id": "c-write", "tone": "v"}]),
        wait(500),
        scene(say="**plan** dit ce qui va changer, sans rien toucher.", show=["c-plan"], link=[L("c-init", "c-plan")]),
        wait(500),
        scene(say="**apply** applique ce plan, après un `yes`.", show=["c-apply", "c-real"],
              link=[L("c-plan", "c-apply"), L("c-apply", "c-real")]),
        wait(700),
        scene(say="Un besoin change : on **réécrit**, puis plan et apply. init ne revient qu'avec un nouveau provider, module ou backend.",
              link=[L("c-real", "c-write", dashed=True)], set=[{"id": "c-write", "tone": "y"}]),
        wait(800),
        scene(say="Et quand l'infrastructure ne sert plus, **destroy** la supprime en entier.", show=["c-destroy"],
              link=[L("c-real", "c-destroy")], set=[{"id": "c-write", "tone": "v"}, {"id": "c-real", "tone": "n"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "infrastructure-as-code", "title": "L'infrastructure as code", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "code"}, {"tone": "b", "label": "Terraform"},
               {"tone": "g", "label": "infrastructure"}, {"tone": "r", "label": "erreur, suppression"}],
    "entities": d_ents + p_ents + c_ents,
    "steps": [step_d, step_p, step_c],
}
write(lesson, *outputs(HERE, "infrastructure-as-code.scene.json", "infrastructure-as-code"))
