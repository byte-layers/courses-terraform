---
title: "03 - Ranger le state de dev dans GitLab"
description: "Créer la machine de dev avec un state local, déclarer le backend http et sa configuration partielle, migrer le state dans GitLab, puis constater depuis deux terminaux que GitLab verrouille le state."
---

## 03.1 - Créer la machine de dev, state sur le poste

> ⚠️ Faites cette étape dans le terminal où vous avez passé le jeton en 02.3 : les deux variables n'existent que dans celui-là.

<!-- goal: run -->

Le state de dev va quitter votre poste pour GitLab, en 03.3. Pour qu'il ait quelque chose à déplacer, créez la machine de dev, comme dans le lab [Ranger la machine EC2 en module et en environnements](https://byte-layers.com/fr/labs/terraform-aws-modules) ; répondez `yes` :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform apply -var-file=dev.tfvars
```

Le state est pour l'instant un fichier du dossier, que seul votre poste voit :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && ls terraform.tfstate
```

```verify
D=~/byte-layers/terraform/aws-gitops/environments/dev
grep -q '"module": "module.ec2"' "$D/terraform.tfstate" 2>/dev/null || { echo "Le state local de dev ne contient pas la machine : lancez terraform apply -var-file=dev.tfvars dans $D."; exit 1; }
echo "La machine de dev tourne, son state est sur votre poste."
```

## 03.2 - Déclarer le backend http de dev

<!-- goal: configure -->

> ℹ️ **Rappel : backend ou state ?** Le **backend** est l'endroit et la façon de ranger le state : ici `http`, l'API de votre projet GitLab. Le **state** est ce qui y est rangé. Un même backend range plusieurs states, chacun sous son nom, le dernier mot de son adresse :

```mermaid
flowchart LR
  dev["environments/dev"] -- "backend.hcl : …/state/dev" --> sdev
  prod["environments/prod"] -- "backend.hcl : …/state/prod" --> sprod
  subgraph gl["Votre projet GitLab : backend http"]
    sdev["state dev"]
    sprod["state prod"]
  end
```

Les adresses du backend changent d'un environnement à l'autre, et le bloc `backend` n'accepte pas de variables : `terraform init` le lit avant tout le reste. Le bloc reste donc vide dans `providers.tf`, et ses réglages viennent d'un fichier à part, `backend.hcl`, donné à `terraform init` : une **configuration partielle**. Ce fichier ne contient aucun secret, il va dans Git ; l'identifiant et le jeton viennent des variables de 02.3.

🚧 **À compléter** : dans `~/byte-layers/terraform/aws-gitops/environments/dev/providers.tf`, ajoutez la ligne du backend dans le bloc `terraform`, après `required_providers`, et remplacez le `____`.

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.75.0"
    }
  }

  backend "____" {} # le type de backend qui parle à une API HTTP, voir le 📖
}

provider "aws" {
  region = "eu-west-3"
}
```

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-gitops/environments/dev/backend.hcl` avec ce contenu, et remplacez chaque `____`. Sur une instance GitLab à vous, remplacez aussi `https://gitlab.com` par son adresse.

```hcl
address        = "https://gitlab.com/api/v4/projects/____/terraform/state/____" # numéro du projet (02.1), puis dev
lock_address   = "____" # l'adresse ci-dessus, suivie de /lock : où poser le verrou
unlock_address = "____" # la même que lock_address : où le lever
lock_method    = "POST"
unlock_method  = "DELETE"
retry_wait_min = 5
```

Les trois dernières lignes sont fixes : GitLab pose le verrou par une requête `POST`, le lève par `DELETE`, et `retry_wait_min` fait attendre Terraform au moins 5 secondes avant de renvoyer une requête qui a échoué, sur une erreur du réseau ou du serveur. Un state verrouillé, lui, est refusé tout de suite, comme le montre 03.4.

📖 [Terraform : configuration partielle d'un backend](https://developer.hashicorp.com/terraform/language/backend#partial-configuration) · [Le backend http](https://developer.hashicorp.com/terraform/language/backend/http#configuration-variables) · [GitLab : state Terraform](https://docs.gitlab.com/user/infrastructure/iac/terraform_state/#access-the-state-from-your-local-machine)

```hint
Avec le projet numéro `12345678` : `address = "https://gitlab.com/api/v4/projects/12345678/terraform/state/dev"`, puis la même suivie de `/lock` pour `lock_address` et `unlock_address`.
```

````solution
`environments/dev/providers.tf` :

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.75.0"
    }
  }

  backend "http" {}
}

provider "aws" {
  region = "eu-west-3"
}
```

`environments/dev/backend.hcl`, avec le numéro de votre projet :

```hcl
address        = "https://gitlab.com/api/v4/projects/12345678/terraform/state/dev"
lock_address   = "https://gitlab.com/api/v4/projects/12345678/terraform/state/dev/lock"
unlock_address = "https://gitlab.com/api/v4/projects/12345678/terraform/state/dev/lock"
lock_method    = "POST"
unlock_method  = "DELETE"
retry_wait_min = 5
```
````

```verify
D=~/byte-layers/terraform/aws-gitops/environments/dev
grep -q '____' "$D/providers.tf" "$D/backend.hcl" 2>/dev/null && { echo "providers.tf ou backend.hcl : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq 'backend *"http" *\{' "$D/providers.tf" || { echo "providers.tf : il manque backend \"http\" {} dans le bloc terraform."; exit 1; }
[ -f "$D/backend.hcl" ] || { echo "Pas de backend.hcl dans $D."; exit 1; }
grep -Eq '^address *= *"https?://[^"]+/api/v4/projects/[0-9]+/terraform/state/dev"' "$D/backend.hcl" || { echo "backend.hcl : address doit être https://…/api/v4/projects/<numéro>/terraform/state/dev."; exit 1; }
grep -Eq '^lock_address *= *"[^"]+/terraform/state/dev/lock"' "$D/backend.hcl" || { echo "backend.hcl : lock_address doit finir par /terraform/state/dev/lock."; exit 1; }
grep -Eq '^unlock_address *= *"[^"]+/terraform/state/dev/lock"' "$D/backend.hcl" || { echo "backend.hcl : unlock_address doit finir par /terraform/state/dev/lock."; exit 1; }
grep -Eqi '^ *(password|username)' "$D/backend.hcl" && { echo "backend.hcl ne doit contenir ni identifiant ni mot de passe : ils viennent de TF_HTTP_USERNAME et TF_HTTP_PASSWORD."; exit 1; }
echo "Le backend de dev est déclaré."
```

## 03.3 - Migrer le state de dev dans GitLab

<!-- goal: run, observe -->

Changer de backend se fait avec `terraform init`. **`-backend-config=backend.hcl`** lui donne la configuration partielle ; **`-migrate-state`** lui demande de copier le state existant vers le nouveau backend :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform init -migrate-state -backend-config=backend.hcl
```

Terraform trouve le state local et propose de le copier :

```text
Initializing the backend...
Do you want to copy existing state to the new backend?
  Pre-existing state was found while migrating the previous "local" backend to the
  newly configured "http" backend. No existing state was found in the newly
  configured "http" backend. Do you want to copy this state to the new "http"
  backend? Enter "yes" to copy and "no" to start with an empty state.
```

Répondez `yes` : `Successfully configured the backend "http"!`. Demandez le plan : Terraform lit maintenant le state dans GitLab.

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform plan -var-file=dev.tfvars
```

`No changes. Your infrastructure matches the configuration.` : le state copié dans GitLab connaît la machine. Si le plan veut au contraire tout créer, la copie n'a pas eu lieu (réponse `no`) : gardez le fichier local et refaites l'init.

Le fichier local n'est plus lu ; supprimez-le, avec sa sauvegarde :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && rm -f terraform.tfstate terraform.tfstate.backup
```

Dans votre projet GitLab, **Operate**, puis **Terraform states** : le state `dev` y figure, avec sa date de mise à jour et qui l'a écrit.

![La page Terraform states de GitLab : le state dev, mis à jour par Alice Replay](assets/gb-03-state-dev.png)

> ⚠️ **`HTTP remote state endpoint requires auth`** ou **`401 Unauthorized`** : `TF_HTTP_USERNAME` ou `TF_HTTP_PASSWORD` n'existe pas dans ce terminal, le jeton a expiré, ou il n'a pas la portée `api`. Refaites 02.3 dans ce terminal.

```verify
D=~/byte-layers/terraform/aws-gitops/environments/dev
grep -q '"type": *"http"' "$D/.terraform/terraform.tfstate" 2>/dev/null || { echo "dev n'utilise pas le backend http : terraform init -migrate-state -backend-config=backend.hcl."; exit 1; }
grep -q '/terraform/state/dev"' "$D/.terraform/terraform.tfstate" || { echo "dev n'utilise pas le state nommé dev : relisez address dans backend.hcl, puis refaites l'init."; exit 1; }
grep -qi '"password": *"[^"]' "$D/.terraform/terraform.tfstate" && { echo ".terraform/terraform.tfstate contient un mot de passe, passé par -backend-config : révoquez ce jeton, puis refaites l'init avec TF_HTTP_PASSWORD."; exit 1; }
if [ -n "$TF_HTTP_PASSWORD" ]; then
  (cd "$D" && "$(command -v terraform || command -v tofu)" state list 2>/dev/null | grep -q '^module.ec2.aws_instance') || { echo "Le state de dev dans GitLab ne contient pas la machine : la copie n'a pas eu lieu. Si le fichier local existe encore, refaites terraform init -migrate-state -backend-config=backend.hcl et répondez yes."; exit 1; }
fi
[ -s "$D/terraform.tfstate" ] && { echo "Le state local existe encore : supprimez terraform.tfstate et terraform.tfstate.backup."; exit 1; }
echo "Le state de dev est dans GitLab."
```

## 03.4 - Constater le verrou depuis deux terminaux

<!-- goal: observe -->

🧪 **Expérience.** Un backend distant verrouille le state pour tout le monde. Que voit un second Terraform pendant qu'un premier applique ?

Dans votre terminal, lancez un apply avec une autre IP, pour qu'il ait un changement à proposer, et **ne répondez pas** à sa question : il garde le verrou tant qu'il attend.

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform apply -var-file=dev.tfvars -var my_ip=203.0.113.7
```

Ouvrez un **second terminal**. Les variables de 02.3 n'y existent pas : refaites `export TF_HTTP_USERNAME=…` et le `read -rs`, puis demandez un plan :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform plan -var-file=dev.tfvars
```

Le plan est refusé, et Terraform dit qui tient le verrou : l'utilisateur et la machine du poste qui applique.

```text
Error: Error acquiring the state lock

Error message: HTTP remote state already locked: ID=…
Lock Info:
  ID:        …
  Who:       alice@mon-poste
  Created:   …
```

Le verrou est posé dans **GitLab** : il arrête tout le monde, sur tous les postes, et bientôt le pipeline. Dans **Operate**, **Terraform states**, le state `dev` porte un cadenas.

![La page Terraform states de GitLab : le state dev marqué Locked](assets/gb-03-state-locked.png)

Dans le premier terminal, répondez `no` : l'apply s'arrête sans rien changer, et le verrou est levé.

> ⚠️ **Un verrou orphelin.** Un Terraform arrêté brutalement laisse son verrou posé. Pour le lever : `terraform force-unlock <ID>`, avec l'`ID` affiché dans l'erreur, ou **Unlock** dans *Operate > Terraform states*. Faites-le seulement après avoir vérifié que personne n'applique vraiment.

📖 [Terraform : le verrouillage du state](https://developer.hashicorp.com/terraform/language/state/locking) · [terraform force-unlock](https://developer.hashicorp.com/terraform/cli/commands/force-unlock)
