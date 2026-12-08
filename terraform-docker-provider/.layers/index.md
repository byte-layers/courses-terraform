---
title: "Piloter Docker avec Terraform"
description: "Lab Terraform : décrire en HCL une image, un conteneur et un volume Docker, puis traduire une pile compose WordPress + MySQL en Terraform, lire le graphe de dépendances et ajouter Adminer."
tags:
  - lab
  - terraform
  - docker
  - iac
difficulty: beginner
duration: 60
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Décrire en HCL des conteneurs, un réseau et des volumes Docker, traduire une pile compose WordPress + MySQL en Terraform et lire le graphe de dépendances que Terraform en déduit."
  goal_verbs: [configure, run, observe]
  level: beginner
  profile: [learner, professional]
  knows: ["le cycle init, plan, apply, destroy et le state (terraform-first-config)", "docker run, les volumes, les réseaux, et lire un compose.yaml (docker-compose, skill)", "Docker qui tourne sur le poste"]
  subject: [kreuzwerker/docker, "contrainte ~>", docker_image, docker_container, docker_volume, docker_network, image_id, référence, dépendance implicite, bloc imbriqué, volumes, networks_advanced, ports, env, "update in-place", "-/+", terraform graph, DAG]
  scaffold: kit
  scaffold_reason: "Le provider Docker est nouveau : la démo donne la structure de chaque bloc, l'apprenant complète le provider et la référence à l'image, puis la traduction du compose part d'un squelette où db est presque complet et où wordpress est à écrire sur son modèle ; une solution de référence reste disponible."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

Au lab précédent, Terraform a géré un fichier texte. Ici, il gère de vraies briques d'infrastructure : des **images**, des **conteneurs**, des **volumes** et un **réseau** Docker, grâce au provider `kreuzwerker/docker`. Docker sert de terrain d'entraînement : gratuit, local, et fait des mêmes briques qu'un cloud. Un réseau Docker joue le rôle d'un sous-réseau, un volume celui d'un disque, un conteneur celui d'une machine. Les réflexes que vous prenez ici, déclarer, relier, planifier, appliquer, sont ceux d'un projet sur AWS ou Azure ; seuls les types de ressources changent.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Créer un conteneur, puis lui monter un volume | objectif, deux expériences |
| 02 | Traduire en Terraform une pile compose WordPress + MySQL, puis la monter | support, objectif |
| 03 | Lire le graphe de dépendances, ajouter Adminer | expérience, objectif |

**Niveau** : vous avez fait le lab [Créer sa première ressource Terraform](https://byte-layers.com/fr/labs/terraform-first-config) : `init`, `plan`, `apply`, `destroy` et le state vous sont familiers. Vous connaissez Docker : `docker run`, les volumes, les réseaux, et vous savez lire un `compose.yaml`, ce qu'enseigne le skill [Décrire une application avec Compose](https://byte-layers.com/fr/skills/docker-compose).

**Ce qu'il faut** : Terraform (ou OpenTofu, en tapant `tofu` à la place de `terraform`), et Docker qui tourne sur votre poste : Docker Desktop sous macOS ou Windows, le moteur Docker sous Linux. Près de 2 Go d'images à télécharger (Ubuntu, MySQL, WordPress, Adminer). Les ports 8888 et 8081 de votre poste doivent être libres.

**Vos fichiers** vivent dans `~/byte-layers/terraform/docker-demo` pour la démo, détruite à la fin de l'étape 01, et dans `~/byte-layers/terraform/wordpress` pour la pile. La pile reste en place à la fin : le lab [Paramétrer une configuration Terraform](https://byte-layers.com/fr/labs/terraform-hcl-variables) la reprend. La fin du lab dit comment l'arrêter si vous faites une pause.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
