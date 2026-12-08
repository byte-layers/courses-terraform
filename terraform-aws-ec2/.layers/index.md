---
title: "Créer une machine EC2 gratuite avec Terraform"
description: "Lab Terraform sur AWS : une machine EC2 de l'offre gratuite dans la région de Paris, son type et son image choisis par des sources de données, un pare-feu ouvert à votre seule IP, une connexion SSH avec une paire de clés, puis tout détruire."
tags:
  - lab
  - terraform
  - iac
  - aws
difficulty: beginner
duration: 45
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
  knows: ["le cycle init, plan, apply, destroy de Terraform (terraform-first-config)", "se connecter à une machine avec ssh", "un compte AWS"]
  subject: [aws, provider aws, région, eu-west-3, offre gratuite, EC2, type d'instance, AMI, source de données, data, aws_ec2_instance_types, free-tier-eligible, aws_ami, security group, VPC par défaut, paire de clés, key_name, aws_instance, IP publique, output, ec2-user, destroy]
  scaffold: kit
  scaffold_reason: "AWS est nouveau pour ce public : chaque fichier part d'un squelette avec sa structure et un exemple, l'apprenant écrit les arguments à partir des # TODO ; une solution de référence est disponible en dernier recours."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

Jusqu'ici, Terraform a créé des fichiers sur votre poste. Son vrai terrain, c'est le **cloud** : des machines louées à la minute chez un fournisseur, créées et détruites par son API. Ce lab crée la plus simple d'entre elles, une machine virtuelle **EC2** chez Amazon Web Services (AWS), dans la région de Paris, puis vous vous y connectez en SSH. La machine choisie fait partie de l'**offre gratuite** d'AWS, et la dernière étape détruit tout ce que le lab a créé.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Préparer le compte AWS : alerte de budget, utilisateur, clés d'accès, paire de clés SSH | support |
| 02 | Déclarer le provider AWS et la région de Paris | objectif |
| 03 | Faire choisir à Terraform un type de machine gratuit et une image | objectif |
| 04 | Écrire le pare-feu et la machine, puis l'appliquer | objectif |
| 05 | Se connecter en SSH, puis couper l'accès pour voir le pare-feu agir | objectif et expérience |
| 06 | Tout détruire | objectif |

**Niveau** : vous avez fait le lab [Créer sa première ressource Terraform](https://byte-layers.com/fr/labs/terraform-first-config) : `init`, `plan`, `apply` et `destroy` vous sont connus. Vous savez ce qu'est une connexion SSH. AWS est nouveau : chaque fichier à écrire part d'un squelette.

**Ce qu'il faut** :

- Terraform (ou OpenTofu : tapez `tofu` au lieu de `terraform`, le reste est identique) ;
- un client `ssh` et `curl`, présents sur macOS, Linux et dans Git Bash ;
- un **compte AWS** à vous, avec une carte bancaire enregistrée : AWS la demande à l'inscription, même pour l'offre gratuite.

**Ce que ça coûte** : rien, tant que votre compte est dans l'offre gratuite et que vous allez jusqu'à l'étape 06. Cette offre a une durée limitée : 12 mois pour un compte créé avant le 15 juillet 2025 ; depuis, des crédits et une période gratuite fixés à l'inscription. Hors offre, la machine, son disque et son adresse IPv4 publique sont facturés au temps passé : quelques centimes pour la durée du lab. Une machine oubliée, elle, continue de compter : l'étape 01 pose une alerte de budget qui vous prévient dès le premier centime, avec quelques heures de retard : AWS ne compte pas les dépenses en temps réel.

**Vos fichiers** vivent dans `~/byte-layers/terraform/aws-ec2`. Vos clés d'accès AWS et votre clé SSH restent **hors** de ce dossier, dans `~/.aws` et `~/.ssh`.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
