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

Le code voyage par Git, pas le state, et c'est voulu : il contient des secrets en clair. Pour Karim, rien n'existe : son plan veut tout créer, et son apply ferait un doublon ou échouerait sur des noms pris. Envoyer le fichier ne règle rien : deux copies divergent au premier apply.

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
| un **verrou partagé** | un apply en cours bloque tous les autres, sur tous les postes ; `terraform force-unlock` lève un verrou resté orphelin |
| un **historique** | les versions précédentes du state, pour revenir en arrière après une erreur : GitLab les garde d'office ; pour S3, GCS ou Azure, il faut activer le versionnage du stockage |
| un **accès contrôlé** et un **chiffrement au repos** | le state, et ses secrets, ne sont lisibles que par qui a les droits, et chiffrés sur le disque du service |

Les ressources décrites ne changent pas : seul un bloc `backend` s'ajoute dans le bloc `terraform`, et `terraform init -migrate-state` copie le state existant vers le nouveau backend.

## 3 - Les familles de backends

Chaque grand fournisseur a le sien, et les plateformes de code aussi.

| Backend | Où vit le state | Verrou |
|---|---|---|
| `http`, avec GitLab | dans le projet GitLab, *Operate > Terraform states* | par l'API de GitLab |
| `s3` | un bucket AWS S3, ou un stockage compatible (MinIO, Ceph…) | un fichier de verrou dans le bucket (`use_lockfile = true`) |
| `azurerm` | un conteneur Azure Blob Storage | un bail posé sur le blob |
| `gcs` | un bucket Google Cloud Storage | un fichier de verrou dans le bucket |
| HCP Terraform | le service de HashiCorp, déclaré par un bloc `cloud` | intégré, avec l'exécution à distance des plans |

On choisit souvent celui de la plateforme déjà utilisée : l'équipe d'Alice et Karim, qui a son code et sa CI dans GitLab, prend le backend de GitLab ; une équipe sur AWS prendrait S3.

Lequel choisir ?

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
    explanation: "Le partage et le verrou partagé sont la raison d'être d'un backend distant ; la vitesse des plans ne change pas."
```

## 4 - Les contraintes d'un bloc backend

Le bloc `backend` est lu **avant** tout le reste, à l'init : Terraform n'y accepte ni variables (`var.…`), ni locals, ni références (OpenTofu, depuis sa version 1.8, y évalue variables et locals). Ce qui change d'une personne ou d'un environnement à l'autre se donne à l'init : le bloc reste vide ou incomplet dans le code, et `terraform init -backend-config=fichier.hcl` le complète. C'est une **configuration partielle** :

```hcl
terraform {
  backend "s3" {
    use_lockfile = true # le reste viendra de -backend-config
  }
}
```

Le fichier passé à l'init complète le bloc :

```hcl
# backend.hcl, un fichier par environnement
bucket = "equipe-state"
key    = "boutique/prod.tfstate"
region = "eu-west-3"
```

`terraform init -backend-config=backend.hcl` assemble les deux. Les secrets (jeton, clé d'accès) passent, eux, par des variables d'environnement, jamais par un fichier versionné.

Une autre conséquence : **un state par environnement**. Si Alice et Karim gèrent une recette et une production dans le même state, un `destroy` de la recette emporte la production. On sépare donc les states, par exemple un dossier ou un fichier `-backend-config` par environnement, ou les **workspaces** de Terraform, qui donnent plusieurs states à une même configuration.

Le **backend** et le **state** ne sont donc pas la même chose : le backend est l'endroit et la façon de ranger, le state est ce qui y est rangé. Un même backend range plusieurs states, chacun sous son propre nom :

```mermaid
flowchart LR
  rec["Configuration de la recette"] --> s1
  prod["Configuration de la production"] --> s2
  subgraph b["Un backend distant"]
    s1["state recette"]
    s2["state production"]
  end
```

Ce nom se donne dans la configuration partielle. Avec `s3`, c'est la `key` de l'exemple plus haut ; avec `http` vers GitLab, c'est le dernier mot de l'adresse, ici `recette` :

```hcl
# backend.hcl de la recette
address        = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/recette"
lock_address   = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/recette/lock"
unlock_address = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/recette/lock"
```

> ⚖️ **Remarque.** Un backend distant protège le state, mais le state reste un secret : quiconque peut le lire lit les mots de passe qu'il contient. Les droits sur le backend se règlent comme ceux d'un coffre. OpenTofu sait en plus chiffrer le state lui-même, côté client, avant de l'envoyer.

Pour finir :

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
  - prompt: "La recette et la production partagent un même state. Quel risque ?"
    answers:
      - "Aucun, tant que le backend est distant"
      - "Un destroy ou une erreur sur la recette touche aussi la production"
    correct: 2
    explanation: "Un state, c'est un périmètre : on en garde un par environnement."
```

## Récap

- Le **backend** est l'endroit où vit le state ; le backend **local**, un fichier, ne se partage pas, et son verrou ne protège qu'un poste.
- Un backend **distant** donne un **state commun**, un **verrou partagé**, souvent un **historique** et un accès contrôlé, chiffré au repos.
- Les familles : **`http`** vers GitLab, **`s3`** (et compatibles), **`azurerm`**, **`gcs`**, **HCP Terraform**.
- Le bloc backend refuse les variables : **configuration partielle** par `-backend-config`, secrets par variables d'environnement.
- **Un state par environnement**, pour qu'une erreur reste dans son périmètre ; un backend en range plusieurs, chacun sous son nom : la `key` pour `s3`, la fin de l'adresse pour `http`.

> 📖 [Terraform : les backends](https://developer.hashicorp.com/terraform/language/backend) · [Le verrouillage du state](https://developer.hashicorp.com/terraform/language/state/locking) · [GitLab : state Terraform](https://docs.gitlab.com/user/infrastructure/iac/terraform_state/#access-the-state-from-your-local-machine) · [Le backend s3](https://developer.hashicorp.com/terraform/language/backend/s3)

```ack
J'ai compris
```
