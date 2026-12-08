---
title: "03 - Une ressource optionnelle, une liste construite"
description: "Retirer les conteneurs de travail, rendre Adminer optionnel avec une variable booléenne et une condition dans count, puis construire l'environnement du conteneur MySQL à partir d'une map avec une expression for."
---

Deux outils de plus, qui servent dans presque chaque configuration : la **condition**, pour qu'une ressource existe ou non selon un réglage, et l'expression **`for`**, pour fabriquer une collection à partir d'une autre. 03.1 est un **support** ; 03.2 et 03.3 sont des **objectifs**.

## 03.1 - Ranger les conteneurs de travail

Les conteneurs `alpha`, `beta` et `gamma` ont servi. Supprimer leur fichier suffit : ce qui n'est plus dans le code est détruit au prochain apply.

```exec
cd ~/byte-layers/terraform/wordpress && rm workers.tf && terraform apply
```

Le plan annonce `Plan: 0 to add, 0 to change, 4 to destroy.` : trois conteneurs et l'image `ubuntu`. Répondez `yes`.

```verify
D=~/byte-layers/terraform/wordpress
[ ! -f "$D/workers.tf" ] || { echo "workers.tf existe encore dans $D."; exit 1; }
! docker inspect wp-lab-default-alpha >/dev/null 2>&1 || { echo "wp-lab-default-alpha existe encore : terraform apply, puis yes."; exit 1; }
echo "Les conteneurs de travail sont détruits."
```

## 03.2 - Adminer à la demande

<!-- goal: configure, run -->

Adminer sert à regarder la base pendant un dépannage ; il n'a pas à tourner en permanence. Une variable de type `bool` dira s'il faut le créer.

L'**expression conditionnelle** s'écrit `condition ? valeur_si_vraie : valeur_si_fausse`. Dans `count`, elle donne 1 ou 0 instance : `count = var.with_adminer ? 1 : 0`. Une ressource en `count` a des adresses à crochets : l'image d'Adminer devient `docker_image.adminer[0]`, et le conteneur doit y faire référence ainsi.

🚧 **À écrire** : dans `adminer.tf`, trois gestes.

1. En tête du fichier, déclarez la variable :

```hcl
variable "with_adminer" {
  description = "Ajouter Adminer à la pile"
  type        = bool
  default     = false
}
```

2. Dans l'image **et** dans le conteneur, ajoutez la ligne `count` :

```hcl
resource "docker_image" "adminer" {
  # TODO : count, 1 si var.with_adminer est vraie, sinon 0 (condition ? :)
  name  = "adminer:5.5.1"
}
```

3. Dans le conteneur, la référence à l'image devient `docker_image.adminer[0].image_id`.

📖 [Expressions conditionnelles](https://developer.hashicorp.com/terraform/language/expressions/conditionals#syntax) · [count : référencer une instance](https://developer.hashicorp.com/terraform/language/meta-arguments/count#referring-to-instances)

```hint
`count = var.with_adminer ? 1 : 0`, la même ligne dans les deux blocs. Sans le `[0]`, `terraform plan` répond `Missing resource instance key`.
```

````solution
`adminer.tf` (les lignes modifiées) :

```hcl
resource "docker_image" "adminer" {
  count = var.with_adminer ? 1 : 0
  name  = "adminer:5.5.1"
}

resource "docker_container" "adminer" {
  count = var.with_adminer ? 1 : 0
  name  = "${local.name_prefix}-adminer"
  image = docker_image.adminer[0].image_id
```
````

Appliquez d'abord en demandant Adminer, avec `-var` :

```exec
cd ~/byte-layers/terraform/wordpress && terraform apply -var with_adminer=true
```

Le plan ne crée rien : `docker_container.adminer has moved to docker_container.adminer[0]`, et de même pour l'image, puis `Plan: 0 to add, 0 to change, 0 to destroy.` Terraform reconnaît seul qu'une ressource sans `count` devient l'instance `[0]` : pas besoin de bloc `moved` ici. Répondez `yes`.

Appliquez maintenant sans l'option, donc avec la valeur par défaut `false` :

```exec
terraform apply
```

Le plan détruit Adminer : `Plan: 0 to add, 0 to change, 2 to destroy.` Répondez `yes`. Pour le prochain dépannage, `terraform apply -var with_adminer=true` le recréera.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'variable *"with_adminer"' "$D/adminer.tf" 2>/dev/null || { echo "adminer.tf : il manque la variable with_adminer."; exit 1; }
[ "$(grep -Ec 'count *= *var\.with_adminer *\? *1 *: *0' "$D/adminer.tf")" -ge 2 ] || { echo "adminer.tf : l'image et le conteneur doivent porter count = var.with_adminer ? 1 : 0."; exit 1; }
! docker inspect wp-lab-default-adminer >/dev/null 2>&1 || { echo "wp-lab-default-adminer existe encore : terraform apply sans -var, puis yes."; exit 1; }
TF=$(command -v terraform || command -v tofu)
OUT=$(cd "$D" && "$TF" plan -detailed-exitcode -no-color 2>&1); RC=$?
[ "$RC" = "0" ] || { echo "Le plan n'est pas vide (code $RC) : terraform apply."; exit 1; }
echo "Adminer n'existe que sur demande."
```

## 03.3 - Construire l'environnement de MySQL avec for

<!-- goal: configure -->

Le conteneur `db` reçoit quatre lignes `NOM=valeur` écrites à la main. On peut tenir ces valeurs dans une **map**, plus lisible, et laisser HCL fabriquer la liste. L'**expression `for`** parcourt une collection et en construit une autre :

```hcl
[for nom, valeur in une_map : "${nom}=${valeur}"]
```

Entre crochets, elle produit une **liste** ; pour chaque paire clé-valeur de la map, elle ajoute l'élément écrit après les deux-points.

🚧 **À écrire** : deux gestes.

1. Dans `locals.tf`, ajoutez la map `db_env` au bloc `locals` existant :

```hcl
  db_env = {
    MYSQL_ROOT_PASSWORD = var.mysql_root_pwd
    MYSQL_DATABASE      = var.db_config.database
    MYSQL_USER          = var.db_config.user
    MYSQL_PASSWORD      = var.db_config.password
  }
```

2. Dans `main.tf`, remplacez la liste `env` du conteneur `db` par une seule ligne :

```hcl
  # TODO : env, une expression for sur local.db_env qui donne "NOM=valeur"
```

📖 [Les expressions for](https://developer.hashicorp.com/terraform/language/expressions/for#input-types)

```hint
`env     = [for name, value in local.db_env : "${name}=${value}"]`. Les noms `name` et `value` sont libres.
```

````solution
`main.tf` (le conteneur db) :

```hcl
  env     = [for name, value in local.db_env : "${name}=${value}"]
```
````

Demandez le plan : c'est lui qui dira si la liste produite est la même.

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

`No changes.` La liste produite n'est pas dans le même ordre que l'ancienne (une map se parcourt par ordre alphabétique des clés), mais le provider Docker traite `env` comme un **ensemble**, sans ordre : le contenu est le même, il n'y a rien à faire.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'db_env' "$D/locals.tf" 2>/dev/null || { echo "locals.tf : il manque la map db_env."; exit 1; }
grep -Eq 'env *= *\[ *for ' "$D/main.tf" || { echo "main.tf : env doit être une expression for."; exit 1; }
TF=$(command -v terraform || command -v tofu)
OUT=$(cd "$D" && "$TF" plan -detailed-exitcode -no-color 2>&1); RC=$?
[ "$RC" = "0" ] || { echo "Le plan n'est pas vide (code $RC) : la liste produite doit être exactement l'ancienne. Lisez le plan."; exit 1; }
echo "L'environnement de MySQL est construit par for."
```
