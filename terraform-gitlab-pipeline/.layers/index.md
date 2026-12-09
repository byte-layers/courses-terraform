---
title: "Livrer l'infrastructure par un pipeline GitLab"
description: "Lab Terraform et GitLab CI : un pipeline qui vérifie et planifie à chaque push, la branche dev pour l'environnement dev et main pour prod, puis applique le plan relu et détruit par des jobs manuels, avec les secrets dans les variables CI/CD."
tags:
  - lab
  - terraform
  - iac
  - gitlab
  - ci-cd
  - aws
difficulty: beginner
duration: 60
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Faire planifier un environnement Terraform par un pipeline GitLab à chaque push, puis l'appliquer et le détruire par des jobs manuels, avec les secrets dans les variables CI/CD."
  goal_verbs: [configure, run, observe]
  level: beginner
  profile: [learner, professional]
  knows: ["GitLab CI : stages, jobs, script, variables, un premier pipeline", "le state dans GitLab (terraform-gitlab-backend)"]
  subject: [GitOps, ".gitlab-ci.yml", "workflow:rules", "un environnement par branche", TF_ENV, "image hashicorp/terraform", "terraform fmt -check", "terraform validate", "plan -out", artefact, "when: manual", "environment", "apply d'un plan enregistré", CI_JOB_TOKEN, variables CI/CD masquées, TF_VAR_]
  scaffold: kit
  scaffold_reason: "Le projet des deux labs précédents est le point de départ ; le pipeline est donné avec sa structure, d'après un pipeline de formation existant."
  exercise: fill-in
  exercise_reason: "Même groupe : les clés du pipeline sont données, l'apprenant remplit les valeurs qui le relient au projet (branches, dossier, options de Terraform, déclenchement manuel)."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Jusqu'ici, Terraform tourne sur votre poste, avec vos clés et votre jeton. En équipe, c'est fragile : qui a appliqué quoi, avec quelle version du code ? L'approche **GitOps** répond par Git : le dépôt décrit l'infrastructure voulue, et c'est un **pipeline** qui la vérifie et l'applique, à partir de ce qui est poussé. Ce lab écrit ce pipeline pour le projet des labs précédents : la branche `dev` pilote l'environnement dev, la branche `main` l'environnement prod.

```mermaid
flowchart LR
  push["git push"] --> v["fmt, validate"] --> p["plan<br/>enregistré"] --> a["apply<br/>manuel"] --> d["destroy<br/>manuel"]
  p -. "state dans GitLab" .- a
```

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Ranger les clés d'AWS et vos valeurs dans les variables CI/CD | support |
| 02 | Écrire le pipeline : environnement par branche, vérification, plan, apply et destroy manuels | objectif |
| 03 | Pousser sur `dev`, lire le plan, appliquer, se connecter, détruire | objectif |
| 04 | Livrer en prod par une merge request | objectif |

**Niveau** : vous avez écrit un premier pipeline GitLab CI (stages, jobs, `script`, variables), comme dans le lab [Créer son premier pipeline GitLab](https://byte-layers.com/fr/labs/gitlab-first-pipeline), et fait le lab [Ranger le state des environnements dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-backend). Le pipeline vous est donné avec ses clés ; vous remplissez les valeurs marquées `____`.

**Ce qu'il faut** : le projet `~/byte-layers/terraform/aws-gitops` (son nom : l'infrastructure AWS que le dernier lab de la stack livre en GitOps), construit dans le lab [Ranger la machine EC2 en module et en environnements](https://byte-layers.com/fr/labs/terraform-aws-modules) et poussé sur GitLab, avec ses backends `dev` et `prod`, dans le lab [Ranger le state des environnements dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-backend) ; votre clé d'accès AWS ; des runners pour exécuter les jobs (01.2).

**Ce que ça coûte** : rien sur un compte de formation ou dans l'offre gratuite, si chaque machine créée est détruite par le job `destroy` ; quelques minutes de runner partagé, que gitlab.com décompte du quota mensuel de son offre gratuite.
