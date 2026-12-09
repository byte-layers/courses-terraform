---
title: "Créer une machine EC2 gratuite avec Terraform"
description: "Lab Terraform sur AWS, avec un compte de formation ou le vôtre : une machine EC2 de l'offre gratuite dans la région de Paris, son type et son image demandés à AWS, un pare-feu ouvert à votre seule IP, une connexion SSH avec une paire de clés, puis tout détruire."
tags:
  - lab
  - terraform
  - iac
  - aws
difficulty: beginner
duration: 50
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Créer avec Terraform une machine EC2 gratuite dans la région de Paris, en choisissant son type et son image par des sources de données, s'y connecter en SSH avec une paire de clés, puis tout détruire."
  goal_verbs: [configure, run, secure, connect, observe]
  level: beginner
  profile: [learner, professional]
  knows: ["le cycle init, plan, apply, destroy de Terraform (terraform-first-config)", "se connecter à une machine avec ssh", "un compte AWS de formation remis par le formateur, ou le sien"]
  subject: [aws, provider aws, région, eu-west-3, offre gratuite, EC2, type d'instance, AMI, source de données, data, aws_ec2_instance_types, free-tier-eligible, aws_ami, security group, VPC par défaut, paire de clés, key_name, aws_instance, IP publique, output, ec2-user, destroy]
  scaffold: kit
  scaffold_reason: "AWS est nouveau pour ce public : chaque fichier est donné avec sa structure et ses arguments ; une solution de référence est disponible en dernier recours."
  exercise: fill-in
  exercise_reason: "Le groupe connaît déjà init, plan et apply sur un provider local ; il veut un cas concret sans ralentir : les clés de chaque fichier sont données, l'apprenant cherche et remplit les valeurs (région, filtres, références, port), chaque ____ dit où trouver la sienne."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Jusqu'ici, Terraform a créé des fichiers sur votre poste. Son vrai terrain, c'est le **cloud** : des machines louées à la minute chez un fournisseur, créées et détruites par son API. Ce lab crée la plus simple d'entre elles, une machine virtuelle **EC2** chez Amazon Web Services (AWS), dans la région de Paris, puis vous vous y connectez en SSH. La machine choisie fait partie de l'**offre gratuite** d'AWS, et la dernière étape détruit tout ce que le lab a créé.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Préparer votre accès AWS : compte de formation ou le vôtre, clés d'accès, paire de clés SSH | support |
| 02 | Déclarer le provider AWS et la région de Paris | objectif |
| 03 | Demander à AWS un type de machine gratuit et une image | objectif |
| 04 | Ouvrir SSH à votre seule IP, décrire la machine, l'appliquer | objectif |
| 05 | Se connecter en SSH, puis couper l'accès pour voir le pare-feu agir | objectif et expérience |
| 06 | Tout détruire | objectif |

**Niveau** : vous avez fait le lab [Créer sa première ressource Terraform](https://byte-layers.com/fr/labs/terraform-first-config) : `init`, `plan`, `apply` et `destroy` vous sont connus. Vous savez ce qu'est une connexion SSH. AWS est nouveau : chaque fichier vous est donné avec ses clés, et vous remplissez les valeurs marquées `____`, chacune suivie d'un commentaire qui dit où la trouver.

**Ce qu'il faut** :

- Terraform (ou OpenTofu : tapez `tofu` au lieu de `terraform`, le reste est identique) ;
- un client `ssh` et `curl`, présents sur macOS, Linux et dans Git Bash ;
- un **accès AWS**, l'un des deux :
  - un **compte de formation**, remis par votre formateur : un utilisateur à votre nom dans un compte partagé par le groupe ;
  - **votre propre compte AWS**, avec une carte bancaire enregistrée : AWS la demande à l'inscription, même pour l'offre gratuite.

**Ce que ça coûte** : quelques centimes au plus, rien dans l'offre gratuite, si vous allez jusqu'à l'étape 06. Sur un compte de formation, c'est le compte du formateur qui paie : détruire en fin de lab fait partie du travail. Sur votre compte, l'offre gratuite a une durée limitée : 12 mois pour un compte créé avant le 15 juillet 2025 ; pour un compte créé depuis, AWS donne des crédits et une période gratuite, fixés à l'inscription. Hors offre, la machine, son disque et son adresse IPv4 publique sont facturés au temps passé : quelques centimes pour la durée du lab.

**Vos fichiers** vivent dans `~/byte-layers/terraform/aws-ec2`. Vos clés d'accès AWS et votre clé SSH restent **hors** de ce dossier, dans `~/.aws` et `~/.ssh`.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
