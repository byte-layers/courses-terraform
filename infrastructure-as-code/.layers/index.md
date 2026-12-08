---
title: "L'infrastructure as code avec Terraform"
description: "Ce qu'est l'infrastructure as code, la différence entre décrire un état voulu et enchaîner des étapes, le rôle des providers de Terraform, le cycle init, plan, apply, destroy, et pourquoi Terraform et OpenTofu sont interchangeables."
tags:
  - bit
  - terraform
  - iac
difficulty: beginner
duration: 12
requires: "0.8.0"
contract:
  goal: "Expliquer ce qu'est l'infrastructure as code déclarative, le rôle du moteur et des providers de Terraform, son cycle de travail, et le choix entre Terraform et OpenTofu."
  level: beginner
  profile: [learner, professional]
  knows: ["ce qu'est un serveur, un réseau, une API", "la ligne de commande"]
  subject: [infrastructure as code, déclaratif, impératif, état voulu, idempotent, HCL, provider, provisionnement, gestion de configuration, terraform init, terraform plan, terraform apply, terraform destroy, OpenTofu, licence BSL]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

Créer un serveur, puis un réseau, puis une base de données, à la main dans une console web : ça marche une fois. La deuxième fois, pour un autre environnement, on oublie un réglage ; la troisième, personne ne sait plus ce qui a été fait. L'**infrastructure as code** (IaC) décrit l'infrastructure dans des fichiers, relus et versionnés comme du code, et laisse un outil la créer. Ce bit présente l'idée, et l'outil le plus répandu pour la mettre en œuvre : **Terraform**.

**Pour qui** : toute personne qui sait ce qu'est un serveur, un réseau, une API, et qui utilise la ligne de commande.

> 📅 **Sources vérifiées le 8 décembre 2026** : developer.hashicorp.com, opentofu.org.

# L'infrastructure as code avec Terraform

## 1 - Dire quoi, pas comment

Une équipe a besoin de deux serveurs web et d'un réseau. Elle peut l'écrire de deux façons.

```scene
lesson: assets/infrastructure-as-code.scene.json
step: declare
```

Un script **impératif** enchaîne des étapes : « crée un serveur, puis un deuxième, puis un réseau ». Il dit **comment** faire. Relancé, il refait les étapes, et crée deux serveurs de plus ou échoue. Un fichier **déclaratif** décrit l'**état voulu** : « il doit exister deux serveurs et un réseau ». Il dit **quoi** obtenir. L'outil compare cet état à ce qui existe et ne fait que la **différence**. Relancé dix fois, il donne le même résultat : il est **idempotent**.

Terraform est déclaratif. Pour passer de deux serveurs à trois, on change un chiffre dans le fichier ; Terraform en déduit qu'il faut en créer un.

## 2 - Un moteur, des providers

Terraform ne sait créer aucun serveur lui-même. Il est fait d'un **moteur** et de **providers**.

```scene
lesson: assets/infrastructure-as-code.scene.json
step: providers
```

Le code s'écrit en **HCL** (*HashiCorp Configuration Language*), un langage de configuration fait de blocs, le même quel que soit le fournisseur. Le moteur lit ces blocs et confie chaque ressource au **provider** qui la connaît : `docker` pour des conteneurs, `aws` pour Amazon Web Services, `gitlab` pour des projets GitLab, `local` pour de simples fichiers. Chaque provider appelle l'**API** de son fournisseur. Il en existe des milliers, publiés sur le registre de Terraform.

> ⚖️ **Remarque.** Le langage et le cycle sont communs, pas les ressources : une machine AWS (`aws_instance`) et une machine Azure ne s'écrivent pas pareil. Changer de fournisseur demande de réécrire ces blocs ; l'outil, lui, ne change pas.

## 3 - Créer, puis configurer

L'IaC couvre deux métiers, souvent confiés à deux outils. Le **provisionnement** crée l'infrastructure : machines, réseaux, bases, comptes. C'est le terrain de Terraform. La **gestion de configuration** règle ce qui tourne sur ces machines : paquets installés, fichiers, services. C'est le terrain d'outils comme Ansible, Puppet ou Salt. Les deux se suivent : Terraform crée la machine, Ansible l'installe.

Sauriez-vous les ranger ?

```quiz
title: "Provisionnement ou configuration ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Créer trois machines virtuelles et le réseau qui les relie, chez un fournisseur de cloud."
    answers:
      - "Provisionnement : le terrain de Terraform"
      - "Gestion de configuration : le terrain d'Ansible"
    correct: 1
    explanation: "On crée l'infrastructure elle-même : c'est du provisionnement."
  - prompt: "Installer nginx sur ces machines et y déposer son fichier de configuration."
    answers:
      - "Provisionnement : le terrain de Terraform"
      - "Gestion de configuration : le terrain d'Ansible"
    correct: 2
    explanation: "Les machines existent déjà ; on règle ce qui tourne dessus : c'est de la gestion de configuration."
  - prompt: "Créer un projet GitLab et ses variables de CI."
    answers:
      - "Provisionnement : le terrain de Terraform"
      - "Gestion de configuration : le terrain d'Ansible"
    correct: 1
    explanation: "Un projet GitLab est une ressource créée par une API : le provider gitlab de Terraform le fait. L'infrastructure ne se limite pas aux machines."
```

## 4 - Le cycle : init, plan, apply

Tout changement suit le même cycle de commandes.

```scene
lesson: assets/infrastructure-as-code.scene.json
step: cycle
```

| Commande | Ce qu'elle fait |
|---|---|
| `terraform init` | prépare le dossier : télécharge les providers et les modules, branche le backend du state ; à refaire quand l'un d'eux change |
| `terraform plan` | calcule ce qui va changer, ressource par ressource, **sans rien toucher** |
| `terraform apply` | refait le plan, demande une confirmation (`yes`), puis applique |
| `terraform destroy` | supprime tout ce que la configuration a créé |

Le **plan** est le moment clé : il montre ce qui sera créé, modifié ou supprimé avant que rien ne se passe. Il se relit comme une merge request.

## 5 - Terraform ou OpenTofu

Terraform est édité par HashiCorp, qui appartient à IBM depuis 2025. En août 2023, sa licence est passée de la MPL, libre, à la **BSL** (*Business Source License*) : on peut toujours l'utiliser librement, y compris en entreprise, mais pas bâtir un service concurrent de HashiCorp. En réaction, la communauté a créé **OpenTofu**, une copie de Terraform restée libre, confiée à la Linux Foundation.

Pour l'essentiel, les deux sont **interchangeables** : même langage, mêmes providers, mêmes commandes. On tape `tofu` au lieu de `terraform` (`tofu init`, `tofu plan`…), et un dossier écrit pour l'un marche avec l'autre. Depuis la séparation, chacun ajoute des fonctions qui lui sont propres : c'est en les utilisant qu'un projet cesse d'être portable de l'un à l'autre.

> ⚖️ **Remarque.** En entreprise, le choix tient souvent à l'existant (contrats, outils de HashiCorp déjà en place) ou à une politique sur les licences libres. GitLab, par exemple, a choisi OpenTofu pour ses composants de CI.

Pour finir, quelques questions sur l'ensemble :

```quiz
title: "L'IaC et Terraform"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "On lance deux fois de suite `terraform apply` sur un fichier qui décrit deux serveurs. Combien de serveurs existent ensuite ?"
    answers:
      - "Deux : le second apply ne trouve aucune différence"
      - "Quatre : chaque apply crée les serveurs décrits"
    correct: 1
    explanation: "Terraform est déclaratif et idempotent : il ne fait que la différence entre l'état voulu et l'existant."
  - prompt: "Quelle commande montre ce qui va changer, sans rien modifier ?"
    answers:
      - "terraform init"
      - "terraform plan"
      - "terraform apply"
    correct: 2
    explanation: "plan calcule et affiche les changements ; apply les exécute après confirmation."
  - prompt: "Une équipe passe de Terraform à OpenTofu. Que doit-elle réécrire ?"
    answers:
      - "Tous ses fichiers, dans le langage d'OpenTofu"
      - "Rien dans ses fichiers, tant qu'ils n'utilisent pas de fonction propre à Terraform : elle tape tofu au lieu de terraform"
    correct: 2
    explanation: "OpenTofu lit le même HCL et utilise les mêmes providers ; seule la commande change."
```

## Récap

- L'**infrastructure as code** décrit l'infrastructure dans des fichiers versionnés et relus, appliqués par un outil.
- Terraform est **déclaratif** : on décrit l'**état voulu**, il fait la différence avec l'existant ; il est **idempotent**.
- Un **moteur** lit le **HCL** et délègue à des **providers**, un par fournisseur, qui appellent son API.
- Terraform **provisionne** (crée l'infrastructure) ; la **gestion de configuration** (Ansible…) règle ce qui tourne dessus.
- Le cycle : **init** (providers), **plan** (ce qui va changer), **apply** (après `yes`), **destroy**.
- **OpenTofu**, fork libre de Terraform depuis le passage à la licence BSL, est interchangeable pour l'essentiel : `tofu` au lieu de `terraform`.

Pour aller plus loin : [le state de Terraform](https://byte-layers.com/fr/bits/terraform-state), sa mémoire de ce qu'il a créé.

> 📖 [Terraform : introduction](https://developer.hashicorp.com/terraform/intro) · [Le registre des providers](https://registry.terraform.io/browse/providers) · [OpenTofu](https://opentofu.org/docs/intro/)

```ack
J'ai compris
```
