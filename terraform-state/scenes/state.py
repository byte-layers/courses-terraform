"""Scènes 2D (kit plan) du bit « Le state de Terraform » (courses-terraform/terraform-state).

Exemple propre au bit : un serveur web décrit dans main.tf, créé chez un fournisseur.

Dessin, une sorte = un dessin :
- le code = `v` ; le state = `b` ; ce qui existe chez le fournisseur = `g` ;
- un écart, une dérive, une suppression = `r` ; ce qu'on veut faire remarquer passe en `y`.
Trois colonnes : code (x = -11), state (x = 0), réel (x = 11).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write


def columns(p):
    return [
        ent(f"{p}-code", "layer", (-11, 0), (9.5, 10), "n", title="code", sub="main.tf"),
        ent(f"{p}-state", "layer", (0, 0), (9.5, 10), "n", title="state", sub="terraform.tfstate"),
        ent(f"{p}-real", "layer", (11, 0), (9.5, 10), "n", title="réel", sub="chez le fournisseur"),
    ]


def item(p, col, tone, title, sub, detail=None):
    return ent(f"{p}-{col}-web", "node", (0, 1), (8, 3), tone, parent=f"{p}-{col}", title=title, sub=sub, detail=detail)


# ---------- 1. trois mondes
a_ents = columns("a") + [
    item("a", "code", "v", "serveur web", "2 Go", "Le code décrit l'**état voulu** : un serveur web de 2 Go de mémoire."),
    item("a", "real", "g", "serveur web", "2 Go, id srv-42"),
    item("a", "state", "b", "serveur web", "id srv-42, 2 Go",
         "Le **state** note, pour chaque ressource du code, l'objet réel qui lui correspond : son identifiant et ses attributs."),
]
step_a = {
    "id": "three", "label": "Trois mondes", "title": "Le code, le state, le réel",
    "body": ["Terraform tient trois choses ensemble."],
    "show": ["a-code", "a-state", "a-real", "a-code-web"],
    "script": [
        wait(700),
        scene(say="Le **code** décrit l'état voulu : un serveur web.", set=[{"id": "a-code-web", "tone": "y"}]),
        wait(500),
        scene(say="Le premier **apply** crée le serveur chez le fournisseur, qui lui donne un **identifiant**.",
              show=["a-real-web"], link=[L("a-code-web", "a-real-web", label="apply")], set=[{"id": "a-code-web", "tone": "v"}]),
        wait(700),
        scene(say="Terraform note le lien dans le **state** : cette ressource du code, c'est l'objet `srv-42`.",
              show=["a-state-web"], link=[L("a-real-web", "a-state-web", dashed=True)]),
        wait(800),
        scene(say="Sans le state, Terraform ne saurait pas que ce serveur est **le sien**.", set=[{"id": "a-state", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 2. le plan se calcule contre le state
b_ents = columns("b") + [
    item("b", "code", "v", "serveur web", "2 Go"),
    item("b", "state", "b", "serveur web", "id srv-42, 2 Go"),
    item("b", "real", "g", "serveur web", "2 Go, id srv-42"),
    ent("b-plan", "node", (0, 7.5), (14, 2.6), "y", title="~ mémoire : 2 Go → 4 Go", sub="update in-place"),
]
step_b = {
    "id": "plan", "label": "Le plan", "title": "Le plan compare le code au state",
    "body": ["Un changement dans le code, et ce que le plan en déduit."],
    "show": ["b-code", "b-state", "b-real", "b-code-web", "b-state-web", "b-real-web"],
    "script": [
        wait(700),
        scene(say="On passe le serveur à **4 Go** dans le code.", set=[{"id": "b-code-web", "tone": "y", "sub": "4 Go"}]),
        wait(600),
        scene(say="**plan** relit d'abord le réel par l'API, et met à jour sa copie du state : c'est le **refresh**.",
              link=[L("b-real-web", "b-state-web", label="refresh")], set=[{"id": "b-code-web", "tone": "v"}]),
        wait(700),
        scene(say="Puis il compare le **code** au **state** : la mémoire diffère.",
              link=[L("b-code-web", "b-state-web", label="compare")], set=[{"id": "b-state-web", "tone": "y"}]),
        wait(600),
        scene(say="Le plan annonce une **modification** : seulement ce qui diffère.", show=["b-plan"]),
        wait(800),
        scene(say="**apply** change le réel, puis écrit le nouvel état dans le state.",
              set=[{"id": "b-real-web", "sub": "4 Go, id srv-42", "tone": "y"}, {"id": "b-state-web", "sub": "id srv-42, 4 Go", "tone": "b"}]),
        wait(3000),
    ],
}

# ---------- 3. la dérive
c_ents = columns("c") + [
    item("c", "code", "v", "serveur web", "4 Go"),
    item("c", "state", "b", "serveur web", "id srv-42, 4 Go"),
    item("c", "real", "g", "serveur web", "4 Go, id srv-42"),
    ent("c-hand", "node", (11, -7.5), (8, 2.4), "r", title="console web", sub="un geste à la main"),
    ent("c-plan", "node", (0, 7.5), (14, 2.6), "y", title="+ serveur web", sub="will be created"),
]
step_c = {
    "id": "drift", "label": "La dérive", "title": "Quand le réel change sans Terraform",
    "body": ["Un serveur supprimé à la main, et ce que voit le plan suivant."],
    "show": ["c-code", "c-state", "c-real", "c-code-web", "c-state-web", "c-real-web"],
    "script": [
        wait(700),
        scene(say="Quelqu'un **supprime** le serveur à la main, dans la console du fournisseur.", show=["c-hand"],
              link=[L("c-hand", "c-real-web")], set=[{"id": "c-real-web", "tone": "r", "sub": "supprimé"}]),
        wait(800),
        scene(say="Le code et le state n'en savent rien : le réel a **dérivé**.", set=[{"id": "c-state-web", "tone": "y"}]),
        wait(700),
        scene(say="Au plan suivant, le **refresh** constate l'absence : pour ce plan, le serveur n'existe plus.",
              hide=["c-real-web", "c-hand"], unlink=[{"from": "c-hand", "to": "c-real-web"}],
              set=[{"id": "c-state-web", "tone": "r", "sub": "absent du réel"}]),
        wait(700),
        scene(say="Le code veut toujours un serveur : le plan propose de le **recréer**.", show=["c-plan"],
              set=[{"id": "c-code-web", "tone": "y"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "terraform-state", "title": "Le state de Terraform", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "code"}, {"tone": "b", "label": "state"},
               {"tone": "g", "label": "réel"}, {"tone": "r", "label": "écart"}],
    "entities": a_ents + b_ents + c_ents,
    "steps": [step_a, step_b, step_c],
}
write(lesson, *outputs(HERE, "terraform-state.scene.json", "terraform-state"))
