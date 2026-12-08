---
title: "Boucler et factoriser avec des modules"
description: "Lab Terraform : créer des ressources en série avec count puis for_each, comprendre pourquoi l'adressage par clé est plus sûr, rendre une ressource optionnelle avec une condition, construire une liste avec for, puis ranger la pile WordPress dans un module appelé deux fois."
tags:
  - lab
  - terraform
  - iac
  - docker
difficulty: intermediate
duration: 60
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Créer des ressources en série avec count et for_each, transformer des collections avec for et des conditions, puis ranger la pile WordPress dans un module appelé deux fois pour obtenir deux environnements isolés."
  goal_verbs: [configure, run, observe]
  level: intermediate
  profile: [learner, professional]
  knows: ["variables, outputs, locals et tfvars (terraform-hcl-variables)", "le bloc moved (terraform-hcl-variables)"]
  subject: [count, count.index, length, for_each, each.key, each.value, toset, "adressage par index", "adressage par clé", "expression for", "condition ? :", module, source, "entrées du module", "outputs du module", "module.<nom>.<output>", "required_providers du module", keep_locally]
  scaffold: kit
  scaffold_reason: "La pile paramétrée du lab précédent sert de point de départ : chaque forme nouvelle (count, for_each, condition, for, module) est donnée avec sa structure et un exemple, l'apprenant écrit la ligne qui l'applique ; le second environnement de l'étape 04 est à écrire seul, sur le modèle du premier."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

La pile WordPress est paramétrée, mais chaque ressource y est écrite une fois, à la main. Pour en créer **plusieurs** du même modèle, en rendre une **optionnelle**, ou **dupliquer** toute la pile pour un second environnement, HCL a des boucles, des conditions et des modules. Le fil du lab : chaque refactoring se prouve par le plan, et le plan dit aussi quand un refactoring coûterait cher.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Créer trois conteneurs avec `count`, puis voir ce que coûte le retrait de celui du milieu | support, objectif, expérience |
| 02 | Passer à `for_each` sans rien recréer, refaire l'expérience ; charger les images depuis une map | objectif, expérience |
| 03 | Rendre Adminer optionnel avec une condition ; construire l'environnement de MySQL avec `for` | objectif, expérience |
| 04 | Ranger la pile dans un module, tomber dans le piège de ses providers, l'appeler deux fois | objectif, expérience |

**Niveau** : vous avez fait le lab [Paramétrer une configuration Terraform](https://byte-layers.com/fr/labs/terraform-hcl-variables) : variables, outputs, locals, fichier de secrets et bloc `moved` sont connus. Les nouveautés sont expliquées à leur premier usage ; le second environnement de l'étape 04 est à écrire sans squelette.

**Ce qu'il faut** : Terraform (ou OpenTofu, en tapant `tofu` : les deux outils lisent la même configuration), Docker qui tourne, et la pile du lab précédent, ou la page de rattrapage liée à l'étape 01. L'étape 01 télécharge en plus l'image `ubuntu:24.04` (environ 30 Mo).

**Vos fichiers** vivent dans `~/byte-layers/terraform/wordpress`. À la fin, les deux environnements sont détruits : le lab [Ranger le state dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-state) repart d'une seule instance.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
