---
title: "Organiser un projet Terraform : modules et environnements"
description: "Ranger un projet Terraform en deux dossiers : modules/ pour le code réutilisable, environments/ pour chaque environnement, un module racine avec ses valeurs, son backend et son propre state."
tags:
  - bit
  - terraform
  - iac
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Expliquer comment organiser un projet Terraform en modules réutilisables et en environnements séparés, chacun avec ses valeurs et son state."
  level: beginner
  profile: [learner, professional]
  knows: ["les modules de Terraform (terraform-modules)", "le state de Terraform (terraform-state)"]
  subject: [organisation d'un projet, "modules/", "environments/", environnement, dev, prod, module racine, "<env>.tfvars", "-var-file", un state par environnement]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Un projet Terraform vit rarement dans un seul environnement : on essaie en **dev**, on livre en **prod**, parfois avec une recette entre les deux. On veut les mêmes ressources, avec d'autres tailles et d'autres noms, sans qu'une commande lancée en dev touche la prod. Ce bit présente une organisation répandue : les modules d'un côté, un dossier par environnement de l'autre.

**Pour qui** : toute personne qui connaît les modules, présentés dans [Les modules de Terraform](https://byte-layers.com/fr/bits/terraform-modules), et le rôle du state, présenté dans [Le state de Terraform](https://byte-layers.com/fr/bits/terraform-state).

> 📅 **Sources vérifiées le 9 décembre 2026** : developer.hashicorp.com.

# Organiser un projet Terraform : modules et environnements

## 1 - Découper le code en modules

Prenons une équipe qui livre un site : un réseau et un serveur, en dev et en prod.

```scene
lesson: assets/terraform-project-layout.scene.json
step: modules
```

Le premier besoin : ne pas écrire deux fois le même code. Chaque morceau d'infrastructure, le réseau, le serveur, devient un **module** rangé dans **`modules/`**, avec les trois mêmes fichiers : **`main.tf`** pour ses ressources, **`variables.tf`** pour ce qu'il reçoit, **`outputs.tf`** pour ce qu'il rend. Un module ne dit ni dans quel environnement il tourne, ni avec quelles valeurs.

## 2 - Gérer des environnements

```scene
lesson: assets/terraform-project-layout.scene.json
step: envs
```

Le même code doit tourner en **dev**, pour essayer, et en **prod**, pour de vrai, sans qu'une commande lancée dans l'un touche l'autre. **`environments/`** a un dossier par environnement. Chacun **appelle** les modules dans son `main.tf`, déclare son provider, et son **backend**, l'endroit où Terraform range son state, dans `providers.tf`, et garde **ses valeurs** dans un fichier à son nom, `dev.tfvars`. `prod/` a la même structure.

## 3 - Écrire une fois, jouer partout

```scene
lesson: assets/terraform-project-layout.scene.json
step: split
```

Les deux dossiers se partagent le travail : **`modules/`** dit **comment** construire un réseau ou un serveur, une fois pour toutes ; **`environments/`** dit **avec quelles valeurs** : la taille des machines, leur nombre, la région. Tout le projet :

```text
projet/
├── modules/
│   ├── network/     main.tf  variables.tf  outputs.tf
│   └── server/      main.tf  variables.tf  outputs.tf
└── environments/
    ├── dev/         main.tf  variables.tf  providers.tf  outputs.tf  dev.tfvars
    └── prod/        main.tf  variables.tf  providers.tf  outputs.tf  prod.tfvars
```

Corriger le serveur se fait à un seul endroit, `modules/server`, et vaut pour tous les environnements.

## 4 - Un environnement, c'est un module racine

```scene
lesson: assets/terraform-project-layout.scene.json
step: env
```

Chaque dossier d'`environments/` est un **module racine** : on y lance `terraform init`, `plan` et `apply`. Il déclare le provider et le backend, appelle les modules par leur chemin relatif, `source = "../../modules/server"`, et garde ses **valeurs** dans son propre fichier :

```hcl
# environments/dev/dev.tfvars
instance_type = "t3.micro"

# environments/prod/prod.tfvars
instance_type = "t3.small"
```

Sans option, Terraform ne lit automatiquement que `terraform.tfvars` et les fichiers en `.auto.tfvars`. Un fichier nommé d'après son environnement se passe par **`-var-file`** : `terraform plan -var-file=dev.tfvars`. Le nom dit, dans chaque commande et chaque log, quelles valeurs ont servi.

## 5 - Un state par environnement

```scene
lesson: assets/terraform-project-layout.scene.json
step: state
```

Chaque dossier d'environnement a **son propre state**. Un `terraform destroy` lancé dans `environments/dev` lit le state de dev et ne détruit que ce qu'il contient : la prod n'y figure pas. Si les states sont rangés sur un service partagé, un backend distant, ils vivent au même endroit, chacun sous un nom différent : chaque dossier d'environnement indique le nom de son state dans sa configuration.

> ⚖️ **D'autres organisations.** Ce n'est pas la seule. Autres choix courants : une seule configuration, avec un fichier de valeurs par environnement passé à l'`init` et au `plan` ; les **workspaces** de Terraform, qui donnent plusieurs states à une même configuration ; des outils comme Terragrunt. Les dossiers séparés ont un avantage simple : la différence entre dev et prod se voit en comparant deux dossiers.

## 6 - Quatre questions sur l'organisation d'un projet

```quiz
title: "Organiser un projet"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Le serveur doit ouvrir un port de plus, en dev comme en prod. Où le changez-vous ?"
    answers:
      - "Dans modules/server, une seule fois"
      - "Dans environments/dev puis dans environments/prod"
    correct: 1
    explanation: "Le comment est dans le module : une correction vaut pour tous les environnements qui l'appellent."
  - prompt: "La prod a besoin d'une machine plus grosse que la dev. Où l'écrivez-vous ?"
    answers:
      - "Dans prod.tfvars"
      - "Dans modules/server, avec une condition sur le nom de l'environnement"
    correct: 1
    explanation: "Ce qui diffère d'un environnement à l'autre est une valeur, rangée dans le fichier de l'environnement ; le module reste le même."
  - prompt: "Dans environments/dev, vous lancez terraform plan sans option. Quelles valeurs de dev.tfvars sont lues ?"
    answers:
      - "Toutes : Terraform lit les .tfvars du dossier"
      - "Aucune : il faut -var-file=dev.tfvars"
    correct: 2
    explanation: "Sans option, Terraform ne lit automatiquement que terraform.tfvars et les .auto.tfvars ; un autre fichier se passe par -var-file."
  - prompt: "Un terraform destroy est lancé par erreur dans environments/dev. Que devient la prod ?"
    answers:
      - "Rien : elle n'est pas dans le state de dev"
      - "Détruite aussi : les deux appellent les mêmes modules"
    correct: 1
    explanation: "Un state par environnement : Terraform ne détruit que les ressources du state du dossier où il est lancé."
```

## Récap

- **`modules/`** porte le code réutilisable, écrit une fois ; **`environments/`** un dossier par environnement, qui appelle ces modules.
- Chaque environnement est un **module racine** : on y lance Terraform ; il déclare provider et backend, et garde ses valeurs dans **`<env>.tfvars`**, passé par **`-var-file`**.
- Chaque environnement a **son state** : un plan, un apply ou un destroy lancé en dev ne touche que le state de dev. Un module modifié, lui, vaut pour tous.
- D'autres organisations existent, une configuration unique avec un fichier de valeurs par environnement, les workspaces, Terragrunt : celle-ci rend les différences visibles.

> 📖 [Terraform : la structure d'un module](https://developer.hashicorp.com/terraform/language/modules/develop/structure) · [Les fichiers de définition de variables](https://developer.hashicorp.com/terraform/language/values/variables#variable-definitions-tfvars-files) · [Le state](https://developer.hashicorp.com/terraform/language/state)

```ack
J'ai compris
```
