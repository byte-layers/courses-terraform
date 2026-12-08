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
