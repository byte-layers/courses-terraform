---
title: "Ranger la machine EC2 en module et en environnements"
description: "Lab Terraform sur AWS : déplacer la machine EC2 et son pare-feu dans un module, l'appeler depuis deux environnements, dev et prod, aux valeurs différentes, chacun avec son state, et en exposer l'IP publique."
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
  goal: "Déplacer la configuration d'une machine EC2 dans un module, l'appeler depuis deux environnements aux valeurs différentes, et en exposer l'IP publique."
  goal_verbs: [configure, run, observe]
  level: beginner
  profile: [learner, professional]
  knows: ["le lab terraform-aws-ec2 (provider AWS, sources de données, security group, aws_instance, SSH)", "les modules de Terraform (terraform-modules)", "l'organisation en modules et environnements (terraform-project-layout)"]
  subject: [module, "modules/ec2", "environments/dev", "environments/prod", "bloc module", source, "module.ec2.public_ip", "-var-file", "<env>.tfvars", un state par environnement]
  scaffold: kit
  scaffold_reason: "Le code de la machine vient du lab EC2 : il est donné, déplacé dans un module ; l'apprenant remplit ce qui est nouveau (variables d'environnement, appel du module, sorties)."
  exercise: fill-in
  exercise_reason: "Même groupe que le lab EC2 : les clés de chaque fichier sont données, l'apprenant remplit les valeurs qui font le lien entre le module et ses environnements, chaque ____ dit où trouver la sienne."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

La machine du lab [Créer une machine EC2 gratuite avec Terraform](https://byte-layers.com/fr/labs/terraform-aws-ec2) vit dans un seul dossier, avec un seul state. Pour l'avoir en **dev** et en **prod**, on ne recopie pas ses fichiers : on la range dans un **module**, que chaque environnement appelle avec ses propres valeurs. C'est l'organisation présentée dans le bit [Organiser un projet Terraform](https://byte-layers.com/fr/bits/terraform-project-layout).

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Créer l'arborescence du projet | support |
| 02 | Écrire le module `ec2` : ressources, entrées, sorties | objectif |
| 03 | Appeler le module depuis `dev`, appliquer, se connecter | objectif |
| 04 | Ajouter `prod`, constater les deux states, tout détruire | objectif et expérience |

**Niveau** : vous avez fait le lab EC2 et lu le bit [Les modules de Terraform](https://byte-layers.com/fr/bits/terraform-modules) : provider AWS, sources de données, security group, `aws_instance` et SSH vous sont connus. Chaque fichier vous est donné avec ses clés ; vous remplissez les valeurs marquées `____`, chacune suivie d'un commentaire qui dit où la trouver.

**Ce qu'il faut** : Terraform, `ssh`, `curl`, votre accès AWS dans `~/.aws/credentials` et votre clé privée dans `~/.ssh/<votre nom>.pem`, préparés à l'étape 01 du lab EC2.

**Ce que ça coûte** : quelques centimes au plus, rien dans l'offre gratuite, si vous allez jusqu'au bout : l'étape 04 détruit les deux machines. Sur un compte de formation, c'est le compte du formateur qui paie.

**Vos fichiers** vivent dans `~/byte-layers/terraform/aws-gitops`. Ce nom dit ce que devient le projet : votre infrastructure AWS, livrée à la fin de la stack en **GitOps**, où le dépôt Git décrit l'infrastructure voulue et un pipeline l'applique. Les labs [Ranger le state des environnements dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-backend) et [Livrer l'infrastructure par un pipeline GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-pipeline) reprennent ce même dossier.
