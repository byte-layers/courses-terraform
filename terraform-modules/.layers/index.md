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

Une configuration Terraform grossit vite : des fichiers, des machines, des réseaux, chacun avec ses réglages. Recopier les mêmes blocs pour un second projet, ou un second environnement, c'est multiplier les endroits à corriger. Le **module** range un ensemble de ressources dans un dossier, avec ses entrées et ses sorties, pour l'appeler autant de fois qu'il faut. Ce bit explique ce qu'est un module, ce qui y entre et ce qui en sort, et comment on l'appelle.

**Pour qui** : toute personne qui connaît le cycle `init`, `plan`, `apply` de Terraform et les blocs `variable` et `output`.

> 📅 **Sources vérifiées le 9 décembre 2026** : developer.hashicorp.com.

# Les modules de Terraform

## 1 - Un module, c'est un dossier

Prenons une équipe qui écrit les pages d'un petit site, une par fichier, avec le provider `local` : il écrit des fichiers sur le poste, sans compte cloud.

```scene
lesson: assets/terraform-modules.scene.json
step: folder
```

Pour Terraform, **tout dossier de fichiers `.tf` est un module**. Celui où vous lancez `terraform plan` est le **module racine**. Un autre dossier, ici `modules/fichier`, devient un **module enfant** dès qu'un bloc `module` du module racine l'appelle : ses ressources entrent alors dans le même plan, le même `apply`, le même state.

## 2 - Des variables en entrée, des outputs en sortie

```scene
lesson: assets/terraform-modules.scene.json
step: io
```

Un module ne voit que ce qu'on lui passe. Ce qui change d'un usage à l'autre, ici le nom et le texte de la page que le module écrit, entre par ses blocs **`variable`**. Ce que l'appelant doit connaître, ici le chemin du fichier, sort par ses blocs **`output`**. Le dossier `modules/fichier` :

```hcl
# modules/fichier/variables.tf
variable "nom" {
  type = string
}

variable "texte" {
  type    = string
  default = "Bientôt en ligne"
}

# modules/fichier/main.tf
resource "local_file" "page" {
  filename = "${var.nom}.txt"
  content  = var.texte
}

# modules/fichier/outputs.tf
output "chemin" {
  value = local_file.page.filename
}
```

`nom` n'a pas de `default` : il est **obligatoire** à l'appel. `texte` en a un : il est facultatif.

## 3 - Appeler un module, une ou plusieurs fois

```scene
lesson: assets/terraform-modules.scene.json
step: call
```

Pour utiliser `modules/fichier`, le module racine l'appelle par un bloc **`module`**. Ce bloc porte un nom, libre, choisi par l'appelant : le préfixer par le module appelé, `fichier_accueil`, dit d'un coup d'œil ce que fait l'appel. Viennent ensuite la **`source`**, le chemin du dossier du module, puis une valeur pour chaque variable. Le même module s'appelle deux fois, avec d'autres valeurs :

```hcl
# main.tf du module racine
module "fichier_accueil" {
  source = "./modules/fichier"
  nom    = "accueil"
  texte  = "Bienvenue sur le site"
}

module "fichier_contact" {
  source = "./modules/fichier"
  nom    = "contact"
}

output "chemin_accueil" {
  value = module.fichier_accueil.chemin
}
```

Deux fichiers sont créés, `accueil.txt` et `contact.txt` ; le second garde le texte par défaut. Un output du module se lit par **`module.<nom>.<output>`**, ici `module.fichier_accueil.chemin`. Ajouter un bloc `module`, ou changer sa `source`, demande un nouveau `terraform init`.

> ⚖️ **Un module, une chose qui a du sens.** Un module bien découpé porte **une** chose qui a du sens seule : un réseau, une machine et son pare-feu, un stockage. Un module qui enveloppe une seule ressource sans rien y ajouter, comme celui-ci, n'apporte en vrai qu'un niveau de plus à lire : il sert ici d'exemple.

## 4 - Quatre questions sur les modules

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
  - prompt: "Le module racine déclare une variable dossier. Dans modules/fichier, la ressource écrit var.dossier, mais le module ne déclare pas cette variable. Que se passe-t-il ?"
    answers:
      - "Le module lit la variable du module racine"
      - "Terraform refuse : le module ne voit que ses propres variables"
    correct: 2
    explanation: "Un module ne voit que ce qu'on lui passe : il faut déclarer dossier dans le module et la passer dans le bloc module."
  - prompt: "Comment le module racine lit-il l'output chemin de l'appel nommé fichier_contact ?"
    answers:
      - "module.fichier_contact.chemin"
      - "modules.fichier.chemin"
    correct: 1
    explanation: "Un output se lit par module.<nom de l'appel>.<nom de l'output>."
  - prompt: "Vous ajoutez un bloc module, puis lancez terraform plan. Terraform répond Module not installed. Que manque-t-il ?"
    answers:
      - "Un terraform init"
      - "Un terraform apply"
    correct: 1
    explanation: "init prépare les modules, comme il installe les providers ; il se relance à chaque bloc module ajouté, ou quand une source change."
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
