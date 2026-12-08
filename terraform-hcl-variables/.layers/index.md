---
title: "Paramétrer une configuration Terraform"
description: "Lab Terraform : sortir les valeurs en dur d'une pile WordPress + MySQL avec des variables typées, des outputs, un fichier tfvars de secrets hors de Git, un objet et des locals, puis renommer une ressource sans la recréer grâce à moved."
tags:
  - lab
  - terraform
  - iac
difficulty: intermediate
duration: 50
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Sortir les valeurs en dur de la pile WordPress : variables typées, outputs, fichiers tfvars, secrets sensibles hors de Git et locals pour un préfixe de noms commun, sans changer l'infrastructure obtenue."
  goal_verbs: [configure, secure, observe]
  level: intermediate
  profile: [learner, professional]
  knows: ["la pile WordPress + MySQL en HCL (terraform-docker-provider)", "le rôle d'un fichier .gitignore"]
  subject: [variable, description, type, default, "var.", output, terraform output, terraform.tfvars, "*.auto.tfvars", "-var-file", "-var", sensitive, "(sensitive value)", ".sample", string, number, bool, list, map, object, locals, "local.", terraform.workspace, moved]
  scaffold: kit
  scaffold_reason: "La pile du lab précédent sert de point de départ : l'apprenant la modifie lui-même, la structure de chaque nouveau bloc est donnée avec un exemple, et l'objet de la base est écrit sans squelette ; une solution de référence reste disponible."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

La pile WordPress du lab précédent tourne, mais tout y est écrit en dur : le port, l'utilisateur, et surtout les mots de passe, en clair dans `main.tf`. Pour la déployer ailleurs ou la partager, il faut la **paramétrer** : des **variables** en entrée, des **outputs** en sortie, des valeurs fournies par des fichiers `.tfvars`, les secrets gardés hors de Git. Le fil du lab : l'infrastructure reste la même, seul le code change, et le plan le prouve à chaque étape.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Reprendre la pile, sortir le port et l'utilisateur en variables, exposer l'adresse en output | support, objectif |
| 02 | Passer les mots de passe en variables sensibles, dans un fichier ignoré par Git ; constater ce que « sensible » protège | objectif, expérience |
| 03 | Regrouper la base dans un objet, préfixer les noms avec des locals, renommer une ressource sans la recréer | objectif, expérience |

**Niveau** : vous avez fait le lab [Piloter Docker avec Terraform](https://byte-layers.com/fr/labs/terraform-docker-provider), dont vous reprenez la pile. Vous savez à quoi sert un `.gitignore`. Les nouveautés de HCL sont expliquées à leur premier usage ; l'étape 03 en laisse une partie à faire sans squelette.

**Ce qu'il faut** : Terraform (ou OpenTofu, en tapant `tofu`), Docker qui tourne, Git, et la pile du lab précédent, ou la page de rattrapage liée à l'étape 01.

**Vos fichiers** vivent dans `~/byte-layers/terraform/wordpress`. La pile reste en place à la fin : le lab [Boucler et factoriser avec des modules](https://byte-layers.com/fr/labs/terraform-hcl-loops-modules) la reprend.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
