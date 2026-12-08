---
title: "Les modules de Terraform"
description: "Ce qu'est un module Terraform (un dossier de fichiers .tf), comment il reçoit des valeurs par ses variables et en rend par ses outputs, et comment une configuration l'appelle avec un bloc module, une ou plusieurs fois."
tags:
  - bit
  - terraform
  - iac
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Expliquer ce qu'est un module Terraform, comment il reçoit des valeurs (variables) et en rend (outputs), et comment une configuration l'appelle."
  level: beginner
  profile: [learner, professional]
  knows: ["le cycle init, plan, apply de Terraform", "les blocs variable et output"]
  subject: [module, module racine, module enfant, "bloc module", source, "module.<nom>.<output>", réutilisation, "terraform init"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Une configuration Terraform grossit vite : un réseau, des machines, des buckets, chacun avec ses réglages. Recopier les mêmes blocs pour un second projet, ou un second environnement, c'est multiplier les endroits à corriger. Le **module** range un ensemble de ressources dans un dossier, avec ses entrées et ses sorties, pour l'appeler autant de fois qu'il faut. Ce bit explique ce qu'est un module, ce qui y entre et ce qui en sort, et comment on l'appelle.

**Pour qui** : toute personne qui connaît le cycle `init`, `plan`, `apply` de Terraform et les blocs `variable` et `output`.

> 📅 **Sources vérifiées le 9 décembre 2026** : developer.hashicorp.com.

# Les modules de Terraform

## 1 - Un module, c'est un dossier

Prenons une équipe qui range des fichiers dans des buckets de stockage.

```scene
lesson: assets/terraform-modules.scene.json
step: folder
```

Pour Terraform, **tout dossier de fichiers `.tf` est un module**. Celui où vous lancez `terraform plan` est le **module racine**. Un autre dossier, ici `modules/stockage`, devient un **module enfant** dès qu'un bloc `module` du module racine l'appelle : ses ressources entrent alors dans le même plan, le même `apply`, le même state.

## 2 - Des variables en entrée, des outputs en sortie

```scene
lesson: assets/terraform-modules.scene.json
step: io
```

Un module ne voit que ce qu'on lui passe : il n'a accès ni aux variables ni aux ressources de son appelant. Ce qui change d'un usage à l'autre, un nom, une option, entre par ses blocs **`variable`**. Ce que l'appelant doit connaître sort par ses blocs **`output`** ; tout le reste reste caché dedans. Le dossier `modules/stockage` :

```hcl
# modules/stockage/variables.tf
variable "name" {
  type = string
}

variable "versioning" {
  type    = bool
  default = false
}

# modules/stockage/main.tf
resource "aws_s3_bucket" "this" {
  bucket = var.name
}

resource "aws_s3_bucket_versioning" "this" {
  bucket = aws_s3_bucket.this.id
  versioning_configuration {
    status = var.versioning ? "Enabled" : "Suspended"
  }
}

# modules/stockage/outputs.tf
output "arn" {
  value = aws_s3_bucket.this.arn
}
```

Une variable sans `default` est **obligatoire** à l'appel ; avec un `default`, elle est facultative.

## 3 - Appeler un module, une ou plusieurs fois

```scene
lesson: assets/terraform-modules.scene.json
step: call
```

Le module racine l'appelle par un bloc **`module`** : un nom local, la **`source`**, le chemin du dossier, puis une valeur par variable. Le même module peut être appelé deux fois, avec d'autres valeurs :

```hcl
# main.tf du module racine
module "photos" {
  source     = "./modules/stockage"
  name       = "equipe-photos"
  versioning = true
}

module "factures" {
  source = "./modules/stockage"
  name   = "equipe-factures"
}

output "photos_arn" {
  value = module.photos.arn
}
```

Un output du module se lit par **`module.<nom>.<output>`**, ici `module.photos.arn`. Ajouter ou changer un bloc `module` demande un nouveau `terraform init`, qui prépare les modules comme il installe les providers. La `source` peut aussi désigner un dépôt Git ou un module du registre de Terraform.

> ⚖️ **Remarque.** Un module bien découpé porte **une** chose qui a du sens seule : un réseau, une machine et son pare-feu, un stockage. Un module qui enveloppe une seule ressource sans rien y ajouter n'apporte qu'un niveau de plus à lire.

Pour finir :

```quiz
title: "Les modules"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Le dossier où vous lancez terraform plan contient un main.tf. Qu'est-il pour Terraform ?"
    answers:
      - "Un module : celui d'où part le plan"
      - "Rien de particulier tant qu'il n'a pas de bloc module"
    correct: 1
    explanation: "Tout dossier de fichiers .tf est un module ; celui où l'on lance Terraform est le module racine."
  - prompt: "Dans le module stockage, une ressource lit var.region, que le module racine déclare mais ne passe pas à l'appel. Que se passe-t-il ?"
    answers:
      - "Le module lit la variable du module racine"
      - "Terraform refuse : le module ne voit que ses propres variables"
    correct: 2
    explanation: "Un module ne voit que ce qu'on lui passe : il faut déclarer region dans le module et la passer dans le bloc module."
  - prompt: "Comment le module racine lit-il l'output arn de l'appel nommé factures ?"
    answers:
      - "module.factures.arn"
      - "modules.stockage.arn"
    correct: 1
    explanation: "Un output se lit par module.<nom de l'appel>.<nom de l'output>."
  - prompt: "Vous ajoutez un bloc module, puis lancez terraform plan. Terraform répond Module not installed. Que manque-t-il ?"
    answers:
      - "Un terraform init"
      - "Un terraform apply"
    correct: 1
    explanation: "init prépare les modules, comme il installe les providers ; il se relance à chaque bloc module ajouté ou changé."
```

## Récap

- **Tout dossier de fichiers `.tf` est un module** : celui où l'on lance Terraform est le **module racine**, un autre dossier appelé est un **module enfant**.
- Un module reçoit des valeurs par ses **variables**, obligatoires sans `default`, et rend ce qu'il faut par ses **outputs** ; le reste est caché.
- Le bloc **`module`** donne une **`source`** et une valeur par variable ; un même module s'appelle plusieurs fois, et chaque appel a ses ressources.
- On lit un output par **`module.<nom>.<output>`** ; un module ajouté demande un **`terraform init`**.

> 📖 [Terraform : les modules](https://developer.hashicorp.com/terraform/language/modules) · [Le bloc module](https://developer.hashicorp.com/terraform/language/block/module) · [Les sources de modules](https://developer.hashicorp.com/terraform/language/modules/sources)

```ack
J'ai compris
```
