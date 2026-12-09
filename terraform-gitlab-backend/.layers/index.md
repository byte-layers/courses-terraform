---
title: "Ranger le state des environnements dans GitLab"
description: "Lab Terraform : mettre le projet EC2 dans votre projet GitLab, donner à Terraform un jeton par l'environnement, ranger le state de dev puis de prod dans le backend HTTP de GitLab, chacun sous son nom, et constater le verrou partagé."
tags:
  - lab
  - terraform
  - iac
  - gitlab
  - aws
difficulty: beginner
duration: 45
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Ranger le state de chaque environnement dans le backend HTTP de GitLab, migrer le state local, et constater qu'il est partagé et verrouillé."
  goal_verbs: [configure, run, observe]
  level: beginner
  profile: [learner, professional]
  knows: ["le state de Terraform (terraform-state)", "les backends distants (terraform-remote-backend)", "le projet modules et environnements (terraform-aws-modules)", "un compte gitlab.com ou une instance GitLab, Git en ligne de commande"]
  subject: [backend http, GitLab, "Operate > Terraform states", configuration partielle, "backend.hcl", "-backend-config", "-migrate-state", jeton d'accès personnel, TF_HTTP_USERNAME, TF_HTTP_PASSWORD, verrou, un state par environnement]
  scaffold: kit
  scaffold_reason: "Le projet du lab modules est le point de départ ; ce qui se passe dans GitLab (projet, jeton) est un support décrit pas à pas avec des captures."
  exercise: fill-in
  exercise_reason: "Même groupe : les clés du backend sont données, l'apprenant remplit ce qui lui est propre (type du backend, numéro du projet, nom du state)."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Le projet du lab [Ranger la machine EC2 en module et en environnements](https://byte-layers.com/fr/labs/terraform-aws-modules) a deux environnements, chacun avec son state. Mais ces deux states sont des fichiers sur votre poste : un collègue qui clone le projet, ou un pipeline, ne les voit pas, et créerait des doublons. Dans ce lab et le suivant, **GitLab centralise tout** : le code, les states, puis le pipeline. Ce lab range le dossier `aws-gitops` dans votre projet GitLab, et chaque state dans le backend que GitLab offre à chaque projet.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Mettre le projet dans votre projet GitLab, sans ses secrets ni ses states | support |
| 02 | Donner à Terraform un jeton d'accès, par l'environnement | support |
| 03 | Ranger le state de dev dans GitLab, constater le verrou | objectif et expérience |
| 04 | Ranger le state de prod, détruire | objectif |

**Niveau** : vous connaissez le rôle du state et ce qu'apporte un backend distant, présentés dans les bits [Le state de Terraform](https://byte-layers.com/fr/bits/terraform-state) et [Le state partagé](https://byte-layers.com/fr/bits/terraform-remote-backend). Les clés de chaque fichier vous sont données ; vous remplissez les valeurs marquées `____`.

**Ce qu'il faut** : le projet `~/byte-layers/terraform/aws-gitops` (son nom : l'infrastructure AWS que le dernier lab de la stack livre en GitOps) du lab [Ranger la machine EC2 en module et en environnements](https://byte-layers.com/fr/labs/terraform-aws-modules), avec son module `ec2` et ses environnements `dev` et `prod` ; Git ; un compte **gitlab.com** ou une instance GitLab à vous.

**Ce que ça coûte** : la machine de dev tourne quelques minutes ; l'étape 04 la détruit.
