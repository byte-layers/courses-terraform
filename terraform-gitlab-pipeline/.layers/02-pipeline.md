---
title: "02 - Écrire le pipeline"
description: "Compléter .gitlab-ci.yml : un environnement par branche avec workflow:rules, l'image de Terraform et l'accès au state par le jeton du job, les jobs de vérification et de plan enregistré, puis les jobs manuels apply et destroy."
---

## 02.1 - Choisir l'environnement selon la branche

> ℹ️ Le pipeline vit dans un fichier, `.gitlab-ci.yml`, à la racine du dépôt. Vous l'écrivez en trois parties, dans l'ordre où il s'exécute. Cette étape est un **objectif**.

<!-- goal: configure -->

Une seule règle relie Git et les environnements : une branche de travail pilote **dev**, la branche principale du dépôt pilote **prod**. **`workflow:rules`** s'évalue une fois, au début du pipeline : la première règle vraie fixe la variable `TF_ENV` pour tous les jobs. Une branche qui ne correspond à aucune règle ne lance aucun pipeline.

Les jobs tournent dans l'image officielle de Terraform. Son point d'entrée est la commande `terraform` elle-même ; `entrypoint: [""]` le vide, pour que GitLab y lance un shell.

Le state est dans GitLab : le job y accède avec les deux variables que vous avez exportées en 02.3 du lab précédent, `TF_HTTP_USERNAME` et `TF_HTTP_PASSWORD`, mais avec d'autres valeurs : l'identifiant `gitlab-ci-token` et le **jeton du job**, que GitLab crée pour chaque job, révoque à sa fin, et donne au job dans une variable prédéfinie.

Le pipeline se range à la racine du dépôt : le dossier `aws-gitops` que vous avez poussé sur GitLab dans le lab [Ranger le state des environnements dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-backend).

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-gitops/.gitlab-ci.yml` avec ce contenu, et remplacez chaque `____`.

```yaml
stages: [validate, plan, deploy, cleanup]

workflow:
  rules:
    - if: $CI_COMMIT_BRANCH == "____" # la branche qui pilote prod
      variables:
        TF_ENV: prod
    - if: $CI_COMMIT_BRANCH == "dev"
      variables:
        TF_ENV: ____ # l'environnement que pilote la branche dev

default:
  image:
    name: hashicorp/terraform:____ # la version de Terraform de votre poste : terraform version, sans le dernier chiffre
    entrypoint: [""]

variables:
  TF_HTTP_USERNAME: gitlab-ci-token
  TF_HTTP_PASSWORD: $____ # le jeton du job, une variable prédéfinie de GitLab
  TF_IN_AUTOMATION: "true"
```

`TF_IN_AUTOMATION` raccourcit les messages de Terraform qui supposent un humain au clavier.

📖 [GitLab : workflow:rules](https://docs.gitlab.com/ci/yaml/workflow/) · [GitLab : le jeton du job](https://docs.gitlab.com/ci/jobs/ci_job_token/) · [L'image hashicorp/terraform](https://hub.docker.com/r/hashicorp/terraform)

```hint
`main`, `dev`, la version sans son dernier chiffre (`1.17` pour une 1.17.3 ; l'image `1.17` suit les correctifs), et `$CI_JOB_TOKEN`.
```

````solution
`.gitlab-ci.yml`, la première partie :

```yaml
stages: [validate, plan, deploy, cleanup]

workflow:
  rules:
    - if: $CI_COMMIT_BRANCH == "main"
      variables:
        TF_ENV: prod
    - if: $CI_COMMIT_BRANCH == "dev"
      variables:
        TF_ENV: dev

default:
  image:
    name: hashicorp/terraform:1.17
    entrypoint: [""]

variables:
  TF_HTTP_USERNAME: gitlab-ci-token
  TF_HTTP_PASSWORD: $CI_JOB_TOKEN
  TF_IN_AUTOMATION: "true"
```
````

```verify
F=~/byte-layers/terraform/aws-gitops/.gitlab-ci.yml
[ -f "$F" ] || { echo "Pas de $F."; exit 1; }
grep -q '____' "$F" && { echo ".gitlab-ci.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq "\\\$CI_COMMIT_BRANCH == ['\"]main['\"]" "$F" || { echo ".gitlab-ci.yml : la première règle doit tester la branche \"main\"."; exit 1; }
grep -Eq "TF_ENV: *['\"]?dev['\"]?" "$F" || { echo ".gitlab-ci.yml : la branche dev doit donner TF_ENV: dev."; exit 1; }
grep -Eq 'name: *hashicorp/terraform:[0-9]+\.[0-9]+' "$F" || { echo ".gitlab-ci.yml : l'image doit être hashicorp/terraform:<version>, 1.17 par exemple."; exit 1; }
grep -Eq 'TF_HTTP_PASSWORD: *"?\$\{?CI_JOB_TOKEN\}?"?' "$F" || { echo ".gitlab-ci.yml : TF_HTTP_PASSWORD doit valoir \$CI_JOB_TOKEN."; exit 1; }
echo "Le pipeline sait quel environnement piloter."
```

## 02.2 - Vérifier, puis enregistrer le plan

<!-- goal: configure -->

Chaque job commence au même endroit : le dossier de son environnement, puis un `terraform init` avec la configuration partielle du backend. Ce début commun s'écrit une fois, dans un job caché, `.terraform` (le point le cache), que les autres reprennent par **`extends`**.

Deux jobs suivent, automatiques. `fmt-validate` refuse un code mal mis en forme ou incohérent. `plan` calcule le plan et l'**enregistre** dans un fichier, que GitLab garde comme **artefact** : c'est ce plan-là, relu, que le job `apply` appliquera, et pas un plan recalculé plus tard.

🚧 **À compléter** : ajoutez ces jobs à la fin de `.gitlab-ci.yml`, et remplacez chaque `____`.

```yaml
.terraform:
  before_script:
    - cd environments/____ # la variable de l'environnement, fixée par workflow:rules
    - terraform init -backend-config=backend.hcl

fmt-validate:
  extends: .terraform
  stage: validate
  script:
    - terraform fmt -check -recursive ../..
    - terraform validate

plan:
  extends: .terraform
  stage: plan
  script:
    - terraform plan -var-file=$TF_ENV.tfvars -out=____ # le fichier que garde l'artefact, plus bas
  artifacts:
    paths:
      - environments/$TF_ENV/tfplan
    expire_in: 1 day
```

`fmt -check -recursive ../..` relit tout le dépôt depuis le dossier de l'environnement : `../..` en remonte à la racine.

> ⚖️ **Le plan enregistré contient vos valeurs.** Le fichier `tfplan` garde les valeurs des variables, secrets compris, et tout membre du projet peut télécharger l'artefact pendant sa durée de vie. Gardez-la courte (`expire_in`), et, en équipe, limitez qui y accède avec **`artifacts:access`**.

📖 [Terraform : plan -out](https://developer.hashicorp.com/terraform/cli/commands/plan#out-filename) · [GitLab : extends](https://docs.gitlab.com/ci/yaml/#extends) · [GitLab : artifacts](https://docs.gitlab.com/ci/yaml/#artifacts)

```hint
`cd environments/$TF_ENV`, et `-out=tfplan`, le nom que reprend l'artefact.
```

````solution
`.gitlab-ci.yml`, la deuxième partie :

```yaml
.terraform:
  before_script:
    - cd environments/$TF_ENV
    - terraform init -backend-config=backend.hcl

fmt-validate:
  extends: .terraform
  stage: validate
  script:
    - terraform fmt -check -recursive ../..
    - terraform validate

plan:
  extends: .terraform
  stage: plan
  script:
    - terraform plan -var-file=$TF_ENV.tfvars -out=tfplan
  artifacts:
    paths:
      - environments/$TF_ENV/tfplan
    expire_in: 1 day
```
````

```verify
F=~/byte-layers/terraform/aws-gitops/.gitlab-ci.yml
grep -q '____' "$F" && { echo ".gitlab-ci.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq 'cd environments/\$\{?TF_ENV\}?' "$F" || { echo ".gitlab-ci.yml : before_script doit entrer dans environments/\$TF_ENV."; exit 1; }
grep -q 'init -backend-config=backend.hcl' "$F" || { echo ".gitlab-ci.yml : il manque terraform init -backend-config=backend.hcl."; exit 1; }
grep -Eq 'plan .*-out=tfplan' "$F" || { echo ".gitlab-ci.yml : le job plan doit enregistrer son plan avec -out=tfplan."; exit 1; }
echo "Le pipeline vérifie et enregistre le plan."
```

## 02.3 - Appliquer et détruire par des jobs manuels

<!-- goal: configure -->

Un plan peut créer, changer ou **détruire** : on le relit avant de l'appliquer. Cinq mots-clés nouveaux :

- **`when`** : quand le job part ; une de ses valeurs en fait un bouton ▶, que quelqu'un clique après avoir lu le plan ;
- **`needs: [plan]`** : le job `apply` reçoit l'artefact du job `plan`, le fichier `tfplan` ;
- **`environment`** : le déploiement apparaît dans **Operate > Environments** de GitLab ;
- **`on_stop`**, dans le job qui déploie, et **`action: stop`**, dans le job qui détruit : ensemble, ils relient le bouton **Stop** de l'environnement au job `destroy`.

🚧 **À compléter** : ajoutez ces deux jobs à la fin de `.gitlab-ci.yml`, et remplacez chaque `____`.

```yaml
apply:
  extends: .terraform
  stage: deploy
  needs: [plan]
  when: ____ # un bouton, pas un lancement automatique, voir le 📖
  environment:
    name: $TF_ENV
    on_stop: destroy
  script:
    - terraform apply ____ # le fichier de plan, rien d'autre : pas de -var-file
    - terraform output

destroy:
  extends: .terraform
  stage: cleanup
  when: ____ # comme apply
  environment:
    name: $TF_ENV
    action: stop
  script:
    - terraform destroy -auto-approve -var-file=$TF_ENV.tfvars
```

`destroy` n'a pas de plan enregistré : `-auto-approve` répond `yes` à sa place, et c'est le clic sur le bouton qui tient lieu de confirmation.

📖 [GitLab : les jobs lancés à la main](https://docs.gitlab.com/ci/jobs/job_control/#create-a-job-that-must-be-run-manually) · [GitLab : environment](https://docs.gitlab.com/ci/yaml/#environment) · [Terraform : apply d'un plan enregistré](https://developer.hashicorp.com/terraform/cli/commands/apply#apply-saved-plan-mode)

```hint
`when: manual` dans les deux jobs, et `terraform apply tfplan`.
```

````solution
`.gitlab-ci.yml`, la dernière partie :

```yaml
apply:
  extends: .terraform
  stage: deploy
  needs: [plan]
  when: manual
  environment:
    name: $TF_ENV
    on_stop: destroy
  script:
    - terraform apply tfplan
    - terraform output

destroy:
  extends: .terraform
  stage: cleanup
  when: manual
  environment:
    name: $TF_ENV
    action: stop
  script:
    - terraform destroy -auto-approve -var-file=$TF_ENV.tfvars
```
````

`terraform apply tfplan` n'a pas de question à poser : le plan a été relu, il est déjà décidé.

```verify
F=~/byte-layers/terraform/aws-gitops/.gitlab-ci.yml
grep -q '____' "$F" && { echo ".gitlab-ci.yml : il reste une valeur ____ à remplir."; exit 1; }
[ "$(grep -Ec "when: *['\"]?manual['\"]?" "$F")" -ge 2 ] || { echo ".gitlab-ci.yml : apply et destroy doivent être when: manual."; exit 1; }
grep -Eq 'terraform apply +tfplan' "$F" || { echo ".gitlab-ci.yml : apply doit appliquer le plan enregistré : terraform apply tfplan."; exit 1; }
grep -Eq 'needs: *\[ *plan *\]' "$F" || { echo ".gitlab-ci.yml : apply doit avoir needs: [plan], pour recevoir tfplan."; exit 1; }
grep -Eq 'on_stop: *destroy' "$F" || { echo ".gitlab-ci.yml : l'environment de apply doit avoir on_stop: destroy."; exit 1; }
grep -Eq 'action: *stop' "$F" || { echo ".gitlab-ci.yml : l'environment de destroy doit avoir action: stop."; exit 1; }
echo "Le pipeline est écrit."
```

## 02.4 - Mettre le projet en forme avant de pousser

<!-- goal: run -->

Le job `fmt-validate` refuse un fichier mal aligné. Mettez en forme tout le projet sur votre poste, comme il le demandera :

```exec
cd ~/byte-layers/terraform/aws-gitops && terraform fmt -recursive
```

`fmt` affiche les fichiers qu'il a réalignés, souvent ceux où vous avez rempli des `____` ; s'il n'affiche rien, tout était déjà bien mis en forme.

```verify
B=~/byte-layers/terraform/aws-gitops
TF=$(command -v terraform || command -v tofu)
(cd "$B" && "$TF" fmt -check -recursive >/dev/null) || { echo "terraform fmt -check refuse des fichiers : lancez terraform fmt -recursive dans $B."; exit 1; }
echo "Le projet est bien mis en forme."
```
