---
title: "Ranger le state dans GitLab"
description: "Lab Terraform : constater qu'un state local ne se partage pas et que son verrou ne protège qu'un poste, puis migrer le state de la pile WordPress vers le backend HTTP géré par GitLab, avec un jeton hors de tout fichier, et vérifier qu'il est visible et verrouillé pour toute l'équipe."
tags:
  - lab
  - terraform
  - iac
  - gitlab
difficulty: intermediate
duration: 50
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Constater pourquoi un state local ne se partage pas, migrer le state de la pile vers le backend HTTP géré par GitLab, et vérifier qu'il est visible et verrouillé."
  goal_verbs: [configure, secure, observe]
  level: intermediate
  profile: [learner, professional]
  knows: ["la pile WordPress en module (terraform-hcl-loops-modules)", "ce qu'est un backend distant (terraform-remote-backend)", "un projet dans un groupe GitLab (gitlab-python-project-setup)", "créer un jeton d'accès personnel GitLab"]
  subject: [backend, "backend local", "backend distant", "backend http", "-backend-config", "configuration partielle", TF_HTTP_ADDRESS, TF_HTTP_LOCK_ADDRESS, TF_HTTP_USERNAME, TF_HTTP_PASSWORD, lock_method, "migration de state", "-migrate-state", "Operate > Terraform states", verrou, "Error acquiring the state lock", force-unlock, "terraform state pull", CI_JOB_TOKEN, "backend s3"]
  scaffold: kit
  scaffold_reason: "La pile en module du lab précédent sert de point de départ ; le backend et sa configuration partielle sont donnés avec leur structure, l'apprenant y met les adresses de son projet et garde le jeton hors de tout fichier ; une solution de référence reste disponible."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

Jusqu'ici, le **state** de la pile vit dans un fichier, `terraform.tfstate`, sur votre poste. Seul, ça suffit. En équipe, ça ne marche plus : un collègue qui récupère le code n'a pas le state, et rien ne vous empêche de lancer un `apply` en même temps. Le state doit aller dans un **backend distant**, partagé et verrouillé. GitLab en fournit un, dans chaque projet. Le fil du lab : chaque problème est d'abord constaté, puis réglé.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Repartir d'une instance ; constater ce que voit un collègue sans le state, et ce que protège le verrou local | support, expérience |
| 02 | Déclarer le backend HTTP, donner un jeton à Terraform sans l'écrire, migrer le state, le voir dans GitLab | objectif |
| 03 | Constater le verrou partagé avec le collègue ; voir comment une CI s'y branche, et la variante S3 ; tout détruire | expérience, support |

**Niveau** : vous avez fait le lab [Boucler et factoriser avec des modules](https://byte-layers.com/fr/labs/terraform-hcl-loops-modules), dont vous reprenez la pile, après le bit [Le state partagé : les backends distants de Terraform](https://byte-layers.com/fr/bits/terraform-remote-backend). Il vous faut un groupe GitLab, par exemple celui créé par le lab [Préparer un projet GitLab avant sa CI](https://byte-layers.com/fr/labs/gitlab-python-project-setup). Vous savez créer un jeton d'accès personnel GitLab ; la page à ouvrir est rappelée.

**Ce qu'il faut** : Terraform (ou OpenTofu, en tapant `tofu` : le backend se déclare de la même façon), Docker qui tourne, Git, un compte sur [gitlab.com](https://gitlab.com/) ou une instance GitLab à vous, et la pile du lab précédent, ou la page de rattrapage liée à l'étape 01. L'étape 01 demande **deux terminaux** ouverts côte à côte.

**Vos fichiers** vivent dans `~/byte-layers/terraform/wordpress` ; l'étape 01 crée le dossier d'un collègue, `~/byte-layers/terraform/wordpress-collegue`. À la fin, la pile est détruite ; le state, vide, reste dans GitLab.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
