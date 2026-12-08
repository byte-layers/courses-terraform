---
title: "Créer sa première ressource Terraform"
description: "Lab Terraform : installer Terraform (ou OpenTofu), écrire une première ressource local_file, puis la faire vivre de bout en bout : init, plan, apply, lecture du state, modification, fichier supprimé à la main, destroy."
tags:
  - lab
  - terraform
  - iac
difficulty: beginner
duration: 40
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Installer Terraform (ou OpenTofu), écrire une première ressource local_file et la faire vivre de bout en bout : init, plan, apply, lecture du state, modification et remplacement, dérive, destroy."
  goal_verbs: [install, configure, run, observe]
  level: beginner
  profile: [learner, professional]
  knows: ["la ligne de commande : cd, ls, cat, rm", "ce qu'est l'infrastructure as code (infrastructure-as-code)"]
  subject: [terraform, tofu, bloc, resource, type de ressource, nom local, argument, path.module, provider, required_providers, source, version, ".terraform/", .terraform.lock.hcl, init, plan, apply, terraform.tfstate, state list, show, forces replacement, destroy]
  scaffold: kit
  scaffold_reason: "Terraform est nouveau pour ce public : les deux fichiers sont donnés en squelette, avec leur structure et un exemple, et l'apprenant écrit les arguments à partir des # TODO ; une solution de référence est disponible en dernier recours."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

Terraform crée, modifie et détruit de l'infrastructure à partir de fichiers que vous écrivez : vous décrivez ce que vous voulez obtenir, il calcule ce qu'il faut faire. Avant de lui confier des conteneurs ou des machines, ce lab fait tourner sa mécanique sur la ressource la plus simple qui existe : **un fichier texte** sur votre poste. Pas de cloud, pas de Docker, rien à payer ; tout ce que vous verrez ici, le plan, l'apply, le state, le remplacement, vaut pour une vraie infrastructure.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Installer Terraform, ou OpenTofu | objectif |
| 02 | Écrire le provider et la ressource, puis init, plan, apply | objectif |
| 03 | Lire le state, changer une valeur, supprimer le fichier à la main | trois expériences |
| 04 | Tout détruire | objectif |

**Niveau** : vous n'avez jamais utilisé Terraform. Vous savez vous servir d'un terminal (`cd`, `ls`, `cat`, `rm`). Le principe de l'infrastructure as code est expliqué dans le bit [L'infrastructure as code avec Terraform](https://byte-layers.com/fr/bits/infrastructure-as-code) ; ce que Terraform garde en mémoire, dans [Le state de Terraform](https://byte-layers.com/fr/bits/terraform-state), à lire après ce lab. Chaque fichier à écrire part d'un squelette, sauf la seconde ressource de l'étape 03, à écrire seul.

**Ce qu'il faut** : un poste macOS, Linux ou Windows, et le droit d'y installer un programme. Une connexion Internet : Terraform télécharge son provider au premier `init`.

**Terraform ou OpenTofu** : les deux sont interchangeables pour tout ce lab. Les commandes sont écrites avec `terraform` ; si vous choisissez OpenTofu à l'étape 01, tapez `tofu` à la place, le reste est identique. Les vérifications acceptent les deux.

**Vos fichiers** vivent dans `~/byte-layers/terraform/first`. La dernière étape détruit ce que Terraform a créé ; le dossier, lui, reste : supprimez-le quand vous voulez.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
