"""Scènes 2D (kit plan) du bit « Lire un plan, comprendre le graphe » (courses-terraform/terraform-plan-and-graph).

Exemple propre au bit : une application en conteneur, avec son image, son réseau, son volume, et un proxy devant elle.

Dessin, une sorte = un dessin :
- une ressource à créer = `g` ; à modifier sur place = `b` ; à remplacer = `i` ; à détruire = `r` ;
- une ressource déjà là, sans changement = `n` ; ce qu'on veut faire remarquer passe en `y`.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write

# ---------- 1. les quatre symboles
S = [("s-add", "+  create", "g", "image de l'app", "la ressource n'existe pas : elle sera **créée**"),
     ("s-upd", "~  update in-place", "b", "conteneur proxy", "un réglage change, et le fournisseur sait le changer **sur place**"),
     ("s-rep", "-/+  replace", "i", "conteneur app", "un réglage change, que le fournisseur ne sait pas changer : **détruire puis recréer**"),
     ("s-del", "-  destroy", "r", "ancien volume", "la ressource n'est plus dans le code : elle sera **détruite**")]
s_ents = [ent("s-plan", "layer", (0, 0), (30, 15.5), "n", title="terraform plan")]
for k, (i, t, tone, res, d) in enumerate(S):
    s_ents.append(ent(i, "node", (-7, -5.1 + 3.4 * k), (10, 2.6), tone, parent="s-plan", title=t, detail=d))
    s_ents.append(ent(i + "-r", "node", (7.5, -5.1 + 3.4 * k), (10, 2.6), "n", parent="s-plan", title=res))
s_ents.append(ent("s-sum", "node", (0, 9.6), (22, 2.4), "y", title="2 to add, 1 to change, 2 to destroy"))
script = [wait(700)]
for i, t, tone, res, d in S:
    script.append(scene(say=f"`{t.split()[0]}` : {d}.", show=[i, i + "-r"], link=[L(i, i + "-r")]))
    script.append(wait(500))
script += [
    scene(say="Le résumé compte un remplacement **deux fois** : un ajout et une destruction.", show=["s-sum"],
          set=[{"id": "s-rep", "tone": "y"}]),
    wait(3000),
]
step_s = {"id": "symbols", "label": "Symboles", "title": "Quatre symboles dans un plan",
          "body": ["Chaque ressource du plan porte un symbole : ce qui va lui arriver."],
          "show": ["s-plan"], "script": script}

# ---------- 3. le graphe
G = [("g-img", "image", (-12, -5)), ("g-net", "réseau", (-12, 0)), ("g-vol", "volume", (-12, 5)),
     ("g-app", "conteneur app", (0, 0)), ("g-proxy", "conteneur proxy", (12, 0))]
g_ents = [ent(i, "node", at, (7.5, 2.8), "n", title=t) for i, t, at in G]
g_ents[3]["detail"] = "`image = docker_image.app.image_id`, `network = docker_network.net.name`… : chaque **référence** est une flèche du graphe."
g_ents.append(ent("g-note", "node", (0, 8), (24, 2.4), "n", title="vague 1 : image, réseau, volume"))
step_g = {
    "id": "graph", "label": "Le graphe", "title": "Des références au graphe",
    "body": ["Terraform déduit l'ordre des références entre ressources."],
    "show": [i for i, _, _ in G],
    "script": [
        wait(700),
        scene(say="Le conteneur app **fait référence** à l'image, au réseau et au volume.",
              link=[L("g-img", "g-app"), L("g-net", "g-app"), L("g-vol", "g-app")], set=[{"id": "g-app", "tone": "y"}]),
        wait(600),
        scene(say="Le proxy fait référence au **nom** du conteneur app.", link=[L("g-app", "g-proxy")],
              set=[{"id": "g-app", "tone": "n"}, {"id": "g-proxy", "tone": "y"}]),
        wait(700),
        scene(say="Sans flèche entre elles, l'image, le réseau et le volume se créent **en même temps**.", show=["g-note"],
              set=[{"id": "g-proxy", "tone": "n"}, {"id": "g-img", "tone": "g"}, {"id": "g-net", "tone": "g"}, {"id": "g-vol", "tone": "g"}]),
        wait(800),
        scene(say="Puis le conteneur app, dont tout ce qu'il attend existe.", set=[{"id": "g-app", "tone": "g"}, {"id": "g-note", "title": "vague 2 : conteneur app"}]),
        wait(700),
        scene(say="Enfin le proxy. Un **destroy** suit le même graphe, à l'envers.", set=[{"id": "g-proxy", "tone": "g"}, {"id": "g-note", "title": "vague 3 : conteneur proxy"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "terraform-plan-and-graph", "title": "Lire un plan, comprendre le graphe", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "g", "label": "créer"}, {"tone": "b", "label": "modifier"},
               {"tone": "i", "label": "remplacer"}, {"tone": "r", "label": "détruire"}],
    "entities": s_ents + g_ents,
    "steps": [step_s, step_g],
}
write(lesson, *outputs(HERE, "terraform-plan-and-graph.scene.json", "terraform-plan-and-graph"))
