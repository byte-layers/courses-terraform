---
title: "03 - Un state partagé, un verrou partagé"
description: "Brancher le dossier du collègue sur le state de GitLab, constater qu'il voit l'infrastructure et que le verrou l'arrête, lire comment une CI GitLab s'y branche avec CI_JOB_TOKEN et à quoi ressemble la variante S3, puis tout détruire."
---

Le state est dans GitLab ; reste à vérifier qu'il règle les deux problèmes de l'étape 01. 03.1 est une **expérience** ; 03.2, 03.3 et 03.4 sont des **supports**.

## 03.1 - Le collègue, branché sur le même state

<!-- goal: configure, observe -->

🧪 **Expérience.** Le backend et `backend.hcl` sont du code : versionnez-les, dans le dossier principal.

```exec
cd ~/byte-layers/terraform/wordpress && git add providers.tf backend.hcl && git commit -m "State dans GitLab"
```

Passez dans le **second terminal**, celui du collègue. Il récupère ces fichiers :

```exec
cd ~/byte-layers/terraform/wordpress-collegue && git pull
```

Le collègue a besoin de son propre jeton ; ici, le vôtre fait l'affaire. Saisissez-le dans ce terminal, comme en 02.2 :

```exec
read -rs TF_HTTP_PASSWORD && export TF_HTTP_PASSWORD
```

Son dossier utilisait le backend local, sans state. L'option **`-reconfigure`** change de backend sans rien migrer :

```exec
terraform init -reconfigure -backend-config=backend.hcl && terraform plan
```

`No changes.` : le collègue voit maintenant l'infrastructure, puisqu'il lit le même state que vous.

Refaites l'expérience du verrou, entre vos deux dossiers cette fois. Dans le **premier terminal**, lancez le remplacement d'Adminer sans répondre :

```exec
cd ~/byte-layers/terraform/wordpress && terraform apply -replace='module.wp_review.docker_container.adminer[0]'
```

Pendant qu'il attend `Enter a value:`, demandez un plan dans le **second terminal**, chez le collègue :

```exec
terraform plan
```

Le collègue est refusé, par GitLab cette fois :

```text
Error: Error acquiring the state lock

Error message: HTTP remote state already locked:
ID=…
Lock Info:
  ID:        …
  Who:       votre-identifiant-gitlab
  Created:   …
```

Le verrou est cette fois posé dans **GitLab**, qui renvoie ses propres informations : `Who` est le compte GitLab qui le tient. Il arrête tout le monde, sur tous les postes. Dans GitLab, **Operate > Terraform states** montre le state verrouillé, avec un cadenas. Répondez `no` dans le premier terminal : le verrou est levé.

> ⚠️ **Un verrou orphelin.** Si un Terraform s'arrête brutalement (terminal fermé, réseau coupé), son verrou reste posé et bloque toute l'équipe. `terraform force-unlock <ID>`, avec l'`ID` affiché dans l'erreur, ou **Unlock** dans *Operate > Terraform states*, le lève. Avant, assurez-vous que personne n'est réellement en train d'appliquer : lever le verrou d'un apply en cours, c'est risquer le state corrompu qu'il devait éviter.

📖 [terraform force-unlock](https://developer.hashicorp.com/terraform/cli/commands/force-unlock) · [Terraform : le verrouillage du state](https://developer.hashicorp.com/terraform/language/state/locking)

```verify
C=~/byte-layers/terraform/wordpress-collegue
grep -q '"type": *"http"' "$C/.terraform/terraform.tfstate" 2>/dev/null || { echo "Le dossier du collègue n'utilise pas le backend http : git pull, puis terraform init -reconfigure -backend-config=backend.hcl dans $C."; exit 1; }
[ "$(docker inspect -f '{{.State.Running}}' review-wp 2>/dev/null)" = "true" ] || { echo "Le conteneur review-wp ne tourne pas."; exit 1; }
echo "Les deux dossiers partagent le state de GitLab."
```

## 03.2 - En CI, sans jeton à gérer

Dans un pipeline GitLab, personne ne saisit de jeton. Chaque job reçoit une variable prédéfinie, **`CI_JOB_TOKEN`**, un jeton valable le temps du job, que le backend de GitLab accepte. Chaque réglage du backend `http` a sa variable d'environnement : `TF_HTTP_ADDRESS`, `TF_HTTP_LOCK_ADDRESS`, `TF_HTTP_USERNAME`, `TF_HTTP_PASSWORD`… Un job peut donc tout fournir sans `backend.hcl` :

```yaml
variables:
  TF_HTTP_ADDRESS: "${CI_API_V4_URL}/projects/${CI_PROJECT_ID}/terraform/state/wordpress"
  TF_HTTP_LOCK_ADDRESS: "${CI_API_V4_URL}/projects/${CI_PROJECT_ID}/terraform/state/wordpress/lock"
  TF_HTTP_UNLOCK_ADDRESS: "${CI_API_V4_URL}/projects/${CI_PROJECT_ID}/terraform/state/wordpress/lock"
  TF_HTTP_LOCK_METHOD: "POST"
  TF_HTTP_UNLOCK_METHOD: "DELETE"
  TF_HTTP_USERNAME: "gitlab-ci-token"
  TF_HTTP_PASSWORD: "${CI_JOB_TOKEN}"
```

`CI_API_V4_URL` et `CI_PROJECT_ID` sont, eux aussi, fournis par GitLab : la même configuration marche dans n'importe quel projet, sur n'importe quelle instance. Un pipeline qui lance `plan` puis `apply` sur ce state est le sujet d'un lab à venir.

📖 [GitLab : le state Terraform en CI](https://docs.gitlab.com/user/infrastructure/iac/terraform_state/#initialize-an-opentofu-state-as-a-backend-by-using-gitlab-cicd) · [GitLab : CI_JOB_TOKEN](https://docs.gitlab.com/ci/jobs/ci_job_token/)

## 03.3 - La variante S3

GitLab n'est qu'un backend parmi d'autres. Le plus répandu est **`s3`** : le state dans un bucket AWS S3, ou dans tout stockage qui parle le même protocole, comme MinIO, que l'on peut lancer dans un conteneur. Le bloc a la même place, avec d'autres réglages :

```hcl
terraform {
  backend "s3" {
    bucket       = "wp-infra-state"           # le bucket
    key          = "wordpress/terraform.tfstate" # le chemin du state dans le bucket
    region       = "eu-west-3"
    use_lockfile = true                       # le verrou, dans le bucket lui aussi
  }
}
```

Les identifiants viennent, là aussi, de variables d'environnement (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`), jamais du bloc. Pour MinIO, on ajoute l'adresse du service et quelques réglages qui désactivent les contrôles propres à AWS : la page du backend les décrit.

📖 [Le backend s3](https://developer.hashicorp.com/terraform/language/backend/s3#example-configuration)

## 03.4 - Tout détruire

La pile a servi. Dans le premier terminal, détruisez-la :

```exec
cd ~/byte-layers/terraform/wordpress && terraform destroy
```

Répondez `yes`. Le state reste dans GitLab, vide de ressources : supprimez-le dans *Operate > Terraform states* (menu de la ligne, **Remove state file and versions**), ou gardez-le pour la suite. Supprimez aussi le dossier du collègue, `rm -rf ~/byte-layers/terraform/wordpress-collegue`, et **révoquez le jeton** dans **Access tokens** : il n'a plus d'usage.

```verify
! docker inspect review-wp >/dev/null 2>&1 || { echo "review-wp existe encore : terraform destroy dans ~/byte-layers/terraform/wordpress, puis yes."; exit 1; }
echo "La pile est détruite."
```

## Récap

- Le state local ne se partage pas : un collègue qui a le code sans le state voit une infrastructure à créer. Son verrou ne protège qu'un dossier, sur un poste.
- Un **backend** dit où vit le state. Le backend **`http`** joint celui de GitLab : un state par nom, sous `…/api/v4/projects/<ID>/terraform/state/<nom>`.
- Un bloc `backend` refuse les variables : il reste vide dans le code, et ses réglages arrivent à l'init par **`-backend-config=fichier`**, une configuration partielle.
- Le jeton passe par **`TF_HTTP_PASSWORD`**, jamais par un fichier ni par `-backend-config`, que Terraform recopie dans `.terraform/`. En CI, c'est **`CI_JOB_TOKEN`**.
- **`terraform init -migrate-state`** copie le state vers le nouveau backend ; **`-reconfigure`** change de backend sans migrer.
- Le verrou du backend distant arrête tout le monde ; **`force-unlock`** lève un verrou orphelin, avec prudence.
