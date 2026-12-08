---
title: "Lire un plan Terraform, comprendre son graphe"
description: "Les quatre symboles d'un plan Terraform, pourquoi un changement force parfois le remplacement d'une ressource, comment Terraform déduit l'ordre des références entre ressources, et quand écrire depends_on."
tags:
  - bit
  - terraform
  - iac
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Lire un plan Terraform (création, modification sur place, remplacement, destruction), expliquer pourquoi un argument force un remplacement, et comment Terraform ordonne les ressources à partir de leurs références."
  level: beginner
  profile: [learner, professional]
  knows: ["le cycle init, plan, apply de Terraform (infrastructure-as-code)", "le rôle du state (terraform-state)"]
  subject: ["+ create", "~ update in-place", "-/+ replace", "- destroy", "forces replacement", "résumé du plan", référence, dépendance implicite, depends_on, graphe, parallélisme, "terraform graph"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

Avant chaque `apply`, Terraform affiche un **plan** : la liste de ce qu'il va faire, ressource par ressource. Le lire vite et bien est un réflexe essentiel : c'est là qu'on voit qu'un changement anodin va détruire une base. Ce bit apprend à le lire, puis montre comment Terraform décide dans quel ordre agir.

**Pour qui** : toute personne qui connaît le cycle de Terraform et le rôle du state, présentés dans [L'infrastructure as code avec Terraform](https://byte-layers.com/fr/bits/infrastructure-as-code) et [Le state de Terraform](https://byte-layers.com/fr/bits/terraform-state).

> 📅 **Sources vérifiées le 8 décembre 2026** : developer.hashicorp.com.

# Lire un plan Terraform, comprendre son graphe

## 1 - Quatre symboles

Prenons une application en conteneur, avec son image, son volume et un proxy devant elle. On a changé plusieurs choses dans le code ; voici ce que le plan en dit.

```scene
lesson: assets/terraform-plan-and-graph.scene.json
step: symbols
```

| Symbole | Le plan écrit | Ce qui va se passer |
|---|---|---|
| `+` | `will be created` | la ressource est dans le code, pas dans le state : elle sera créée |
| `~` | `will be updated in-place` | un attribut change, et le fournisseur sait le changer sur l'objet existant |
| `-/+` | `must be replaced` | un attribut change, que le fournisseur ne sait pas changer : l'objet est détruit, puis recréé |
| `-` | `will be destroyed` | la ressource est dans le state, plus dans le code : elle sera détruite |

Le plan se termine par un résumé, `Plan: 2 to add, 1 to change, 2 to destroy.` Un remplacement y compte **deux fois**, dans les ajouts et dans les destructions : c'est le chiffre « to destroy » qu'on lit en premier.

## 2 - Pourquoi un remplacement

Dans un remplacement, le plan marque l'attribut responsable :

```text
  # docker_container.app must be replaced
-/+ resource "docker_container" "app" {
      ~ name  = "app" -> "app-v2" # forces replacement
```

C'est le **provider** qui décide, attribut par attribut, s'il sait le modifier sur place. La règle suit le fournisseur : Docker sait changer la politique de redémarrage d'un conteneur qui tourne, pas son nom ni ses volumes ; un cloud sait agrandir le disque d'une machine, pas changer sa région. Un remplacement coupe le service le temps de recréer l'objet, et perd ce qu'il contenait si les données vivaient dedans.

> ⚖️ **Remarque.** Deux réglages du bloc `lifecycle` d'une ressource changent ce comportement : `create_before_destroy = true` crée le nouvel objet avant de détruire l'ancien (le plan écrit alors `+/-`), ce qui réduit la coupure ; `prevent_destroy = true` fait échouer tout plan qui détruirait la ressource, une ceinture de sécurité pour une base de données.

Sauriez-vous prévoir le symbole ?

```quiz
title: "Quel symbole dans le plan ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "On ajoute au code un réseau qui n'existait pas."
    answers:
      - "+ : créé"
      - "~ : modifié sur place"
      - "-/+ : remplacé"
    correct: 1
    explanation: "Une ressource dans le code et absente du state est à créer."
  - prompt: "On change le nom d'un conteneur Docker qui tourne. Le provider ne sait pas renommer un conteneur."
    answers:
      - "~ : modifié sur place"
      - "-/+ : remplacé, avec # forces replacement sur name"
    correct: 2
    explanation: "Un attribut que le fournisseur ne sait pas changer impose de détruire puis recréer."
  - prompt: "On supprime du code le bloc d'un ancien volume."
    answers:
      - "- : détruit"
      - "Rien : Terraform ignore ce qui n'est plus dans le code"
    correct: 1
    explanation: "Le volume est encore dans le state : Terraform le détruit pour que le réel suive le code."
  - prompt: "Le plan finit par « Plan: 1 to add, 0 to change, 1 to destroy. » pour une seule ressource modifiée. Que s'est-il passé ?"
    answers:
      - "Un remplacement : la ressource est détruite puis recréée"
      - "Deux ressources différentes ont changé"
    correct: 1
    explanation: "Un remplacement compte un ajout et une destruction. Le plan détaillé le confirme par -/+ et must be replaced."
```

## 3 - Des références au graphe

On n'écrit jamais l'ordre de création. Terraform le déduit.

```scene
lesson: assets/terraform-plan-and-graph.scene.json
step: graph
```

Quand un attribut cite une autre ressource, `image = docker_image.app.image_id`, c'est une **référence**, de la forme `<type>.<nom>.<attribut>`. Elle crée une **dépendance implicite** : le conteneur ne peut pas être créé avant que l'image existe et ait un identifiant. Avec toutes les références, Terraform construit un **graphe** orienté, sans boucle : chaque ressource est un nœud, chaque référence une flèche.

Il parcourt ce graphe : tout ce qui n'attend rien est créé **en parallèle** (dix opérations à la fois, par défaut), puis ce qui attendait ces ressources, et ainsi de suite. Un `destroy` le parcourt à l'envers : le proxy, puis l'application, puis ce dont elle dépendait. `terraform graph` affiche ce graphe dans le format texte de Graphviz.

## 4 - depends_on, quand il n'y a pas de référence

Parfois, une ressource a besoin d'une autre sans citer aucun de ses attributs : une application qui doit démarrer après sa base de données, qu'elle joint par un nom écrit en dur dans sa configuration. Terraform ne peut pas le deviner. L'argument **`depends_on`** ajoute la flèche à la main :

```hcl
resource "docker_container" "app" {
  # …
  depends_on = [docker_container.db]
}
```

On le réserve à ce cas : une référence dit la même chose, et dit en plus **pourquoi**. Un `depends_on` de trop ralentit le parcours, sans rien apporter.

> ⚖️ **Remarque.** Ce graphe a un cousin dans les pipelines de CI : [`needs`](https://docs.gitlab.com/ci/yaml/#needs) dans GitLab CI déclare qu'un job attend un autre, et les jobs sans lien entre eux tournent en parallèle. Même idée, un graphe orienté sans boucle, écrit à la main dans un cas, déduit des références dans l'autre.

Pour finir, l'ordre et le graphe :

```quiz
title: "L'ordre de Terraform"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un conteneur cite `docker_network.net.name`. Faut-il écrire depends_on pour qu'il soit créé après le réseau ?"
    answers:
      - "Oui, sinon l'ordre est aléatoire"
      - "Non : la référence crée déjà la dépendance"
    correct: 2
    explanation: "Une référence est une dépendance implicite ; depends_on ne sert que quand il n'y en a pas."
  - prompt: "Trois ressources sans aucune référence entre elles : dans quel ordre sont-elles créées ?"
    answers:
      - "Dans l'ordre où elles sont écrites dans le fichier"
      - "En parallèle : aucune n'attend les autres"
    correct: 2
    explanation: "L'ordre d'écriture ne compte pas ; seul le graphe compte, et rien ne les relie."
  - prompt: "Au destroy, une application dépend d'une base. Laquelle est détruite en premier ?"
    answers:
      - "L'application"
      - "La base"
    correct: 1
    explanation: "Le destroy parcourt le graphe à l'envers : on retire d'abord ce qui dépend des autres."
```

## Récap

- Un plan marque chaque ressource : `+` créée, `~` modifiée sur place, `-/+` remplacée, `-` détruite ; le résumé compte un remplacement deux fois.
- `# forces replacement` désigne l'attribut que le **provider** ne sait pas changer sur place ; un remplacement peut couper un service ou perdre des données.
- Une **référence** `<type>.<nom>.<attribut>` crée une **dépendance implicite** ; Terraform en déduit un **graphe** et crée en **parallèle** ce qui n'attend rien. Le destroy le parcourt à l'envers.
- **`depends_on`** ajoute une dépendance sans référence ; à réserver à ce cas.

> 📖 [terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [Le graphe des ressources](https://developer.hashicorp.com/terraform/internals/graph) · [depends_on](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on)

```ack
J'ai compris
```
