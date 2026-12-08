---
title: "02 - Le state dans le backend de GitLab"
description: "Créer le projet wp-infra, déclarer un backend http avec une configuration partielle, donner à Terraform un jeton d'accès personnel par une variable d'environnement jamais écrite dans un fichier, migrer le state, puis le retrouver dans Operate > Terraform states et avec terraform state pull."
---

Un **backend** dit à Terraform où ranger le state. Celui de jusqu'ici, le backend **local**, est un fichier. Un backend **distant** le range sur un service partagé, qui le verrouille pour tous. GitLab en fournit un dans chaque projet, joint par le backend **`http`** de Terraform. Les quatre sections de cette étape sont des **objectifs**.

## 02.1 - Un projet et un backend

<!-- goal: configure -->

Le state appartient à l'infrastructure, pas au script `ipconvert` : il lui faut son projet. Dans votre groupe GitLab, créez un projet vide nommé **`wp-infra`** (**New project**, puis **Create blank project**). Sa visibilité n'a pas d'importance : le state n'est jamais public. GitLab demande le rôle **Developer** pour lire un state, et **Maintainer** pour l'écrire ou le verrouiller : un collègue qui applique doit être Maintainer du projet. Vous en êtes Owner. Sur la page du projet, le menu **⋮** en haut à droite propose **Copy project ID** : notez ce numéro.

Le backend se déclare dans le bloc `terraform`, avec le bloc **`backend "http"`**. Ses réglages lui seront donnés à l'init, par un fichier à part : c'est une **configuration partielle**, et c'est nécessaire, car un bloc `backend` est lu avant tout le reste et Terraform y refuse les `var.…` et les locals (OpenTofu les accepte depuis sa version 1.8, mais la configuration partielle marche avec les deux).

Le fichier à part contient les adresses de l'API de GitLab pour ce state. GitLab range plusieurs states par projet, chacun sous un nom : ici `wordpress`.

| Réglage | Valeur |
|---|---|
| `address` | `https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress` : où lire et écrire le state |
| `lock_address`, `unlock_address` | la même adresse suivie de `/lock` : où poser et lever le verrou |
| `lock_method`, `unlock_method` | `POST` pour poser le verrou, `DELETE` pour le lever, comme l'attend GitLab |
| `username` | votre identifiant GitLab |
| `retry_wait_min` | secondes d'attente avant de réessayer une requête refusée |

Sur une instance GitLab à vous, remplacez `https://gitlab.com` par son adresse.

🚧 **À écrire** : deux fichiers.

1. Dans `providers.tf`, ajoutez le backend dans le bloc `terraform`, après `required_providers` :

```hcl
terraform {
  required_providers {
    # … inchangé
  }

  # TODO : le bloc du backend http, sans réglage
}
```

2. Créez `~/byte-layers/terraform/wordpress/backend.hcl`, en remplaçant `<ID>` par le numéro du projet et l'identifiant par le vôtre :

```hcl
address        = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress"
lock_address   = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress/lock"
unlock_address = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress/lock"
username       = "<votre identifiant GitLab>"
lock_method    = "POST"
unlock_method  = "DELETE"
retry_wait_min = 5
```

Ce fichier ne contient aucun secret : il se versionne. Le mot de passe n'y figure pas, c'est la section suivante.

📖 [Terraform : configuration partielle d'un backend](https://developer.hashicorp.com/terraform/language/backend#partial-configuration) · [Le backend http](https://developer.hashicorp.com/terraform/language/backend/http#configuration-variables) · [GitLab : state Terraform](https://docs.gitlab.com/user/infrastructure/iac/terraform_state/#access-the-state-from-your-local-machine)

```hint
`backend "http" {}`, dans le bloc `terraform { … }`, au même niveau que `required_providers`.
```

````solution
`providers.tf` :

```hcl
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.7"
    }
  }

  backend "http" {}
}

provider "docker" {}
```

`backend.hcl` (avec votre numéro de projet et votre identifiant) :

```hcl
address        = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress"
lock_address   = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress/lock"
unlock_address = "https://gitlab.com/api/v4/projects/<ID>/terraform/state/wordpress/lock"
username       = "<votre identifiant GitLab>"
lock_method    = "POST"
unlock_method  = "DELETE"
retry_wait_min = 5
```
````

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'backend *"http"' "$D/providers.tf" 2>/dev/null || { echo "providers.tf : il manque le bloc backend \"http\"."; exit 1; }
[ -f "$D/backend.hcl" ] || { echo "Pas de backend.hcl dans $D."; exit 1; }
grep -Eq '^address *= *"https?://[^"]+/api/v4/projects/[0-9]+/terraform/state/wordpress"' "$D/backend.hcl" || { echo "backend.hcl : address doit être https://…/api/v4/projects/<numéro>/terraform/state/wordpress, avec le vrai numéro du projet."; exit 1; }
grep -Eq '^lock_address *= *"[^"]+/terraform/state/wordpress/lock"' "$D/backend.hcl" || { echo "backend.hcl : lock_address doit finir par /terraform/state/wordpress/lock."; exit 1; }
! grep -q '<votre identifiant' "$D/backend.hcl" || { echo "backend.hcl : mettez votre identifiant GitLab dans username."; exit 1; }
! grep -Eqi '^ *password' "$D/backend.hcl" || { echo "backend.hcl ne doit pas contenir de mot de passe."; exit 1; }
echo "Le backend est déclaré, ses adresses sont dans backend.hcl."
```

## 02.2 - Un jeton pour Terraform, dans aucun fichier

<!-- goal: secure -->

Pour écrire dans l'API de GitLab, Terraform a besoin d'un **jeton d'accès personnel**. Créez-en un : avatar en haut de la barre latérale, **Edit profile**, puis **Access tokens** (ou **Personal access tokens**) et **Add new token**.

| Champ | Valeur |
|---|---|
| **Token name** | `terraform-wp-infra` |
| **Expiration date** | demain : un jeton de lab n'a pas à vivre plus longtemps |
| **Scopes** | `api` |

Copiez le jeton affiché : GitLab ne le montrera plus.

Le backend `http` lit son mot de passe dans la variable d'environnement **`TF_HTTP_PASSWORD`**. Le jeton ira là, et nulle part ailleurs : ni dans `backend.hcl`, ni dans une option `-backend-config=password=…`, que Terraform recopierait dans `.terraform/`. La commande `read -rs` lit une valeur au clavier sans l'afficher ni l'écrire dans l'historique du shell :

```exec
read -rs TF_HTTP_PASSWORD && export TF_HTTP_PASSWORD
```

🔍 **Comprendre la commande**

| Morceau | Rôle |
|---|---|
| `read TF_HTTP_PASSWORD` | lit une ligne au clavier et la range dans la variable `TF_HTTP_PASSWORD` |
| `-r` | garde les `\` tels quels |
| `-s` | n'affiche pas ce que vous tapez |
| `export TF_HTTP_PASSWORD` | rend la variable visible des programmes lancés depuis ce terminal, dont Terraform |

Collez le jeton, puis **Entrée** : rien ne s'affiche, c'est voulu. La variable vit dans ce terminal seulement ; un nouveau terminal en demandera une nouvelle saisie.

> ⚖️ En équipe, chacun a son jeton, à durée courte, et le révoque quand il n'en a plus besoin. Un jeton partagé dans un fichier finit dans un dépôt.

```verify
D=~/byte-layers/terraform/wordpress
! grep -rqs 'glpat-' "$D"/*.tf "$D"/*.hcl "$D"/*.tfvars || { echo "Un jeton GitLab (glpat-…) est écrit dans un fichier de $D : retirez-le, et révoquez ce jeton."; exit 1; }
echo "Contrôle de sécurité : aucun jeton dans les fichiers du projet. Gardez ce terminal ouvert : la variable n'existe que dans celui-ci."
```

## 02.3 - Migrer le state

<!-- goal: configure, observe -->

Changer de backend se fait avec `terraform init`. L'option **`-backend-config=backend.hcl`** lui donne la configuration partielle ; **`-migrate-state`** lui demande de copier le state existant vers le nouveau backend. Dans le terminal où vous avez saisi le jeton :

```exec
cd ~/byte-layers/terraform/wordpress && terraform init -migrate-state -backend-config=backend.hcl
```

Terraform trouve un state local et propose de le copier :

```text
Initializing the backend...
Do you want to copy existing state to the new backend?
  Pre-existing state was found while migrating the previous "local" backend to the
  newly configured "http" backend. No existing state was found in the newly
  configured "http" backend. Do you want to copy this state to the new "http"
  backend? Enter "yes" to copy and "no" to start with an empty state.
```

Répondez `yes` : `Successfully configured the backend "http"!`. Le fichier local n'est plus lu ; supprimez-le avec sa sauvegarde, puis demandez le plan :

```exec
rm -f terraform.tfstate terraform.tfstate.backup && terraform plan
```

`No changes.` : Terraform a lu le state dans GitLab, sans fichier local. Il le relira là à chaque commande.

> ⚠️ **Piège : `HTTP remote state endpoint requires auth`** ou `401 Unauthorized`.
> - *Cause* : la variable `TF_HTTP_PASSWORD` n'existe pas dans ce terminal, le jeton a expiré, ou il n'a pas le scope `api`.
> - *Correctif* : refaites la saisie de 02.2 dans ce terminal ; au besoin, créez un nouveau jeton.

```verify
D=~/byte-layers/terraform/wordpress
grep -q '"type": *"http"' "$D/.terraform/terraform.tfstate" 2>/dev/null || { echo "Le dossier n'utilise pas le backend http : terraform init -migrate-state -backend-config=backend.hcl."; exit 1; }
! grep -qi '"password": *"[^"]' "$D/.terraform/terraform.tfstate" || { echo ".terraform/terraform.tfstate contient un mot de passe : il a été passé par -backend-config. Révoquez ce jeton, puis refaites l'init avec TF_HTTP_PASSWORD."; exit 1; }
[ ! -s "$D/terraform.tfstate" ] || { echo "Le state local existe encore : supprimez terraform.tfstate et terraform.tfstate.backup."; exit 1; }
echo "Le state est dans GitLab."
```

## 02.4 - Le voir dans GitLab

<!-- goal: observe -->

Dans le projet `wp-infra`, ouvrez **Operate > Terraform states**. Le state `wordpress` y figure, avec la date de sa dernière mise à jour et qui l'a écrit. Le menu de la ligne permet de télécharger le fichier JSON, de verrouiller ou déverrouiller le state, ou de le supprimer.

Terraform le lit aussi, depuis le terminal. `terraform state pull` télécharge le state courant et l'affiche :

```exec
terraform state pull | head -5
```

🔍 **Comprendre la commande**

| Morceau | Rôle |
|---|---|
| `terraform state pull` | télécharge le state depuis le backend et l'affiche, en JSON |
| `\|` | passe cet affichage à la commande suivante |
| `head -5` | n'en garde que les cinq premières lignes |

Vous lisez le début du JSON, avec `"version"`, `"terraform_version"` et `"serial"`, le numéro de version du state, qui augmente à chaque écriture.

📖 [GitLab : voir les states d'un projet](https://docs.gitlab.com/user/infrastructure/iac/terraform_state/#manage-opentofu-state-files) · [terraform state pull](https://developer.hashicorp.com/terraform/cli/commands/state/pull)

Cette observation n'a pas de vérification automatique : le jeton n'existe que dans votre terminal.
