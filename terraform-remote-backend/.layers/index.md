---
title: "Le state partagé : les backends distants de Terraform"
description: "Pourquoi un state local ne se partage pas, ce qu'un backend distant ajoute (state commun, verrou partagé, historique, chiffrement), les familles de backends (GitLab, S3, Azure, GCS, HCP Terraform) et leurs contraintes."
tags:
  - bit
  - terraform
  - iac
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Expliquer pourquoi un state local ne se partage pas, ce qu'un backend distant apporte, quelles familles de backends existent, et les contraintes d'un bloc backend."
  level: beginner
  profile: [learner, professional]
  knows: ["le rôle du state (terraform-state)"]
  subject: [backend, backend local, backend distant, verrou, historique des versions, chiffrement au repos, "backend http", "backend s3", use_lockfile, azurerm, gcs, HCP Terraform, configuration partielle, "-backend-config", un state par environnement]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

Le **state** est la mémoire de Terraform : sans lui, Terraform ne sait pas ce qu'il a créé. Tant qu'il vit dans un fichier sur un poste, une seule personne peut gérer l'infrastructure. Dès qu'une équipe, ou un pipeline, s'en charge, il doit vivre ailleurs : dans un **backend distant**. Ce bit explique pourquoi, ce qu'on y gagne, et quels backends existent.

**Pour qui** : toute personne qui connaît le rôle du state, présenté dans [Le state de Terraform](https://byte-layers.com/fr/bits/terraform-state).

> 📅 **Sources vérifiées le 8 décembre 2026** : developer.hashicorp.com, docs.gitlab.com.

# Le state partagé : les backends distants de Terraform

## 1 - Le state local ne se partage pas

Le **backend** est l'endroit où Terraform range le state. Celui par défaut, le backend **local**, est le fichier `terraform.tfstate` du dossier. Alice a créé l'infrastructure ; Karim, son collègue, clone le code.

```scene
lesson: assets/terraform-remote-backend.scene.json
step: local
```

Le code voyage par Git ; le state, non : le `.gitignore` du dépôt l'exclut (`*.tfstate`, vu avec le state), parce qu'il contient des secrets en clair. Pour Karim, rien n'existe : son plan veut tout créer, et son apply ferait un doublon ou échouerait sur des noms pris. Envoyer le fichier ne règle rien : deux copies divergent au premier apply.

Le backend local a bien un **verrou** : un second Terraform lancé dans le même dossier pendant un apply est refusé. Mais ce verrou porte sur le fichier : il ne protège que ce dossier, sur ce poste.

## 2 - Ce qu'apporte un backend distant

Un backend **distant** range le state sur un service partagé.

```scene
lesson: assets/terraform-remote-backend.scene.json
step: remote
```

| Apport | Ce qu'il change |
|---|---|
| un **state commun** | chaque personne et chaque pipeline voit la même infrastructure |
| un **verrou partagé** | un apply en cours bloque tous les autres, sur tous les postes ; si un Terraform s'arrête brutalement, son verrou reste posé : `terraform force-unlock` le lève |
| un **historique** | les versions précédentes du state, pour revenir en arrière après une erreur. GitLab les garde d'office. Pour S3, GCS ou Azure, il faut activer le versionnage du stockage |
| un **accès contrôlé** et un **chiffrement au repos** | le state, et ses secrets, ne sont lisibles que par qui a les droits, et, selon le service, chiffrés sur son disque |

Les ressources décrites ne changent pas : seul un bloc `backend` s'ajoute dans le bloc `terraform`, et `terraform init -migrate-state` copie le state existant vers le nouveau backend.

## 3 - Les familles de backends

Chaque grand fournisseur de cloud a son backend Terraform, et GitLab, une plateforme de code, aussi. Ils se rangent en trois familles : ceux d'une plateforme de code (GitLab), ceux du stockage d'un cloud (S3, Azure, GCS) et un service dédié (HCP Terraform).

```scene
lesson: assets/terraform-remote-backend.scene.json
step: families
```

| Backend | Où vit le state | Verrou |
|---|---|---|
| `http`, avec GitLab | dans le projet GitLab, *Operate > Terraform states* | par l'API de GitLab |
| `s3` | un bucket AWS S3, ou un stockage compatible (MinIO, Ceph…) | un fichier de verrou dans le bucket (`use_lockfile = true`) |
| `azurerm` | un conteneur Azure Blob Storage | un bail posé sur le blob |
| `gcs` | un bucket Google Cloud Storage | un fichier de verrou dans le bucket |
| HCP Terraform | le service de HashiCorp, déclaré par un bloc `cloud` | intégré, avec l'exécution à distance des plans |

On choisit souvent celui de la plateforme déjà utilisée : l'équipe d'Alice et Karim, qui a son code et sa CI dans GitLab, prend le backend de GitLab ; une équipe sur AWS prendrait S3.

## 4 - Trois questions : quel backend choisir ?

```quiz
title: "Quel backend ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Une équipe a son code et sa CI dans GitLab, et ne veut gérer aucun service de plus."
    answers:
      - "Le backend http, vers les states du projet GitLab"
      - "Le backend local, avec le fichier dans Git"
    correct: 1
    explanation: "GitLab fournit un backend dans chaque projet ; le backend local ne se partage pas, et le state n'a rien à faire dans Git."
  - prompt: "Une équipe héberge tout sur AWS."
    answers:
      - "Le backend s3, avec use_lockfile pour le verrou"
      - "Le backend azurerm"
    correct: 1
    explanation: "Le backend s3 range le state dans un bucket du compte, avec un fichier de verrou à côté."
  - prompt: "Que gagne-t-on au minimum en quittant le backend local pour un backend distant ?"
    answers:
      - "Un state commun et un verrou qui vaut pour tout le monde"
      - "Des plans plus rapides"
    correct: 1
    explanation: "Le partage et le verrou partagé sont la raison d'être d'un backend distant ; la vitesse des plans n'est pas ce qu'il apporte."
```

## 5 - Pas de variable dans le bloc backend

```scene
lesson: assets/terraform-remote-backend.scene.json
step: novar
```

Pour choisir le bucket du state, on aimerait écrire une variable dans le bloc `backend` : `bucket = var.nom`. Ce n'est pas possible. Le bloc `backend` est lu par `terraform init`, **en premier**, avant que Terraform connaisse les variables : `var.nom` n'existe pas encore, et l'init s'arrête :

```text
Error: Variables not allowed
```

Ni variables, ni locals, ni références : le bloc n'accepte que des valeurs écrites en dur. OpenTofu, depuis sa version 1.8, y accepte variables et locals.

## 6 - Compléter le bloc à l'init

```scene
lesson: assets/terraform-remote-backend.scene.json
step: partial
```

Le bucket ou le nom du state changent souvent d'un environnement à l'autre, et le bloc `backend` n'accepte pas de variable. Terraform propose pour cela la **configuration partielle** : ces valeurs vont dans un fichier à part, donné à `terraform init`. Dans le code, le bloc ne garde que ce qui ne change jamais, ici le verrou :

```hcl
# providers.tf
terraform {
  backend "s3" {
    use_lockfile = true
  }
}
```

Le reste va dans un fichier **`backend.hcl`**. Chaque environnement a le sien, dans son dossier : `environments/dev/backend.hcl` désigne le state de dev, `environments/prod/backend.hcl` celui de prod. Celui de la prod :

```hcl
# environments/prod/backend.hcl
bucket = "equipe-state"
key    = "boutique/prod.tfstate"
region = "eu-west-3"
```

Celui de dev a la même forme, avec `key = "boutique/dev.tfstate"`. Dans le dossier de chaque environnement, `terraform init -backend-config=backend.hcl` assemble le bloc du code et ce fichier.

## 7 - Un backend, plusieurs states

```scene
lesson: assets/terraform-remote-backend.scene.json
step: states
```

Le **backend**, c'est l'endroit où l'on range. Le **state**, c'est ce qu'on y range. Un même backend peut ranger plusieurs states.

Alice et Karim ont deux environnements, dev et prod. Avec un seul state pour les deux, un `terraform destroy` lancé pour dev détruirait aussi la prod.

Ils donnent donc à chaque environnement **son propre state**, dans le même backend, sous un nom différent. Ce nom s'écrit dans le `backend.hcl` de l'environnement :

| Backend | Où s'écrit le nom | Pour dev |
|---|---|---|
| `s3` | la `key` | `key = "boutique/dev.tfstate"` |
| `http`, vers GitLab | la fin de l'`address` | `…/terraform/state/dev` |

> ⚖️ **Les workspaces, une autre voie.** Les **workspaces** de Terraform sont une autre façon d'avoir plusieurs states pour une même configuration.

## 8 - Les secrets restent hors des fichiers

```scene
lesson: assets/terraform-remote-backend.scene.json
step: secrets
```

`backend.hcl` ne contient que des adresses et des noms : il se versionne avec le code. Le jeton ou la clé d'accès au backend passent par une **variable d'environnement**, `AWS_SECRET_ACCESS_KEY` pour le backend `s3`, `TF_HTTP_PASSWORD` pour le backend `http` de GitLab, jamais par un fichier versionné.

> ⚖️ **Le state, lui, contient des secrets.** Il ne contient pas le jeton d'accès au backend, mais il contient les valeurs de chaque ressource créée, secrets compris : le mot de passe d'une base de données, une clé générée par Terraform. Quiconque peut lire le state lit donc ces secrets. Les droits sur le backend se règlent comme ceux d'un coffre. OpenTofu sait en plus chiffrer le state lui-même, côté client, avant de l'envoyer.

## 9 - Trois questions sur le bloc backend

```quiz
title: "Le bloc backend"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "On écrit `bucket = var.bucket_name` dans un bloc backend. Que se passe-t-il ?"
    answers:
      - "terraform init refuse : un bloc backend n'accepte pas de variables"
      - "Ça marche, la variable est lue à l'init"
    correct: 1
    explanation: "Le backend est lu avant les variables. La valeur se donne par -backend-config, dans une configuration partielle."
  - prompt: "Où mettre le jeton d'accès au backend ?"
    answers:
      - "Dans le fichier passé à -backend-config, versionné avec le code"
      - "Dans une variable d'environnement, hors de tout fichier versionné"
    correct: 2
    explanation: "Le fichier de configuration partielle se versionne ; le secret passe par l'environnement (TF_HTTP_PASSWORD pour le backend http, AWS_SECRET_ACCESS_KEY pour s3…)."
  - prompt: "Dev et prod partagent un même state. Quel risque ?"
    answers:
      - "Aucun, tant que le backend est distant"
      - "Un destroy ou une erreur sur dev touche aussi la prod"
    correct: 2
    explanation: "Un state, c'est un périmètre : on en garde un par environnement."
```

## Récap

- Le **backend** est l'endroit où vit le state ; le backend **local**, un fichier, ne se partage pas, et son verrou ne protège qu'un poste.
- Un backend **distant** donne un **state commun**, un **verrou partagé**, souvent un **historique** et un accès contrôlé, chiffré au repos selon le service.
- Les familles : **`http`** vers GitLab, **`s3`** (et compatibles), **`azurerm`**, **`gcs`**, **HCP Terraform**.
- Le bloc backend refuse les variables : **configuration partielle** par `-backend-config`, secrets par variables d'environnement.
- **Un state par environnement**, pour qu'une commande lancée en dev ne touche que le state de dev ; un backend en range plusieurs, chacun sous son nom : la `key` pour `s3`, la fin de l'adresse pour `http`.

> 📖 [Terraform : les backends](https://developer.hashicorp.com/terraform/language/backend) · [Le verrouillage du state](https://developer.hashicorp.com/terraform/language/state/locking) · [GitLab : state Terraform](https://docs.gitlab.com/user/infrastructure/iac/terraform_state/#access-the-state-from-your-local-machine) · [Le backend s3](https://developer.hashicorp.com/terraform/language/backend/s3)

```ack
J'ai compris
```
