---
title: "03 - Un objet, des locals, un renommage sans recréation"
description: "Regrouper la connexion à la base dans une variable de type object, préfixer tous les noms Docker avec des locals et lire les remplacements que cela coûte, puis renommer une ressource dans le code sans la recréer grâce à un bloc moved."
---

Trois manières de rendre le code plus clair, et ce que chacune coûte à l'infrastructure. 03.1 et 03.2 sont des **objectifs** ; 03.3 est une **expérience**.

## 03.1 - Regrouper la base dans un objet

<!-- goal: configure -->

La base est décrite par trois valeurs dispersées : son nom, écrit en dur, l'utilisateur et son mot de passe, dans deux variables. Un **type composé** les regroupe en une seule variable :

| Type | Exemple de valeur | Pour |
|---|---|---|
| `list(string)` | `["alpha", "beta"]` | une suite ordonnée de valeurs du même type |
| `map(string)` | `{ mysql = "mysql:8.4" }` | des valeurs du même type, rangées par clé |
| `object({ … })` | `{ user = "wp_user", port = 3306 }` | des attributs nommés, chacun avec son type |

Un `object` se déclare avec la liste de ses attributs et de leurs types, par exemple `type = object({ user = string, port = number })` ; on lit un attribut par `var.<nom>.<attribut>`.

Cette partie est **moins guidée** : pas de squelette.

🚧 **À écrire** :

1. Dans `variables.tf`, remplacez `mysql_user` et `mysql_user_pwd` par une variable `db_config`, de type `object` avec trois attributs `string` : `database`, `user`, `password`. Elle est sensible, puisqu'elle contient un mot de passe.
2. Dans `secrets.auto.tfvars`, remplacez les lignes de `mysql_user_pwd` par la valeur de `db_config`, une valeur d'objet entre accolades, un attribut par ligne ; mettez à jour `secrets.auto.tfvars.sample` de la même façon, avec `<à remplir>` à la place du mot de passe.
3. Dans `main.tf`, faites lire aux deux conteneurs `var.db_config.database`, `var.db_config.user` et `var.db_config.password`, y compris pour `MYSQL_DATABASE` et `WORDPRESS_DB_NAME`, encore écrits en dur.

📖 [Les types composés : object](https://developer.hashicorp.com/terraform/language/expressions/type-constraints#object) · [Donner une valeur d'un type composé](https://developer.hashicorp.com/terraform/language/block/variable#set-a-value-to-a-complex-type)

```hint
Le type s'écrit sur plusieurs lignes : `type = object({` puis `database = string`, `user = string`, `password = string`, puis `})`. Dans le `.tfvars`, `db_config = {` puis une ligne `database = "wordpress"` par attribut, puis `}`. La variable `mysql_root_pwd` ne change pas.
```

````solution
`variables.tf` :

```hcl
variable "wp_port" {
  description = "Port de l'hôte qui mène à WordPress"
  type        = number
  default     = 8888
}

variable "db_config" {
  description = "Connexion de WordPress à MySQL"
  type = object({
    database = string
    user     = string
    password = string
  })
  sensitive = true
}

variable "mysql_root_pwd" {
  description = "Mot de passe de root"
  type        = string
  sensitive   = true
}
```

`secrets.auto.tfvars.sample` (le fichier de secrets suit la même forme, avec `wp_password` et `MySQLRootPassword`) :

```hcl
db_config = {
  database = "wordpress"
  user     = "wp_user"
  password = "<à remplir>"
}
mysql_root_pwd = "<à remplir>"
```

`main.tf` (les lignes modifiées) :

```hcl
    "MYSQL_DATABASE=${var.db_config.database}",
    "MYSQL_USER=${var.db_config.user}",
    "MYSQL_PASSWORD=${var.db_config.password}",
    "WORDPRESS_DB_USER=${var.db_config.user}",
    "WORDPRESS_DB_PASSWORD=${var.db_config.password}",
    "WORDPRESS_DB_NAME=${var.db_config.database}",
```
````

Le plan dit si le refactoring a changé quelque chose à l'infrastructure :

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

`No changes. Your infrastructure matches the configuration.` : même infrastructure, code plus clair. Si le plan propose un changement, une valeur diffère de l'ancienne : comparez-la à celle de l'étape précédente, ou au `compose.yaml` du lab précédent.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'variable *"db_config"' "$D/variables.tf" 2>/dev/null || { echo "variables.tf : il manque la variable db_config."; exit 1; }
grep -Eq 'object *\(' "$D/variables.tf" || { echo "db_config doit être de type object({ … })."; exit 1; }
! grep -Eq 'var\.mysql_user(_pwd)?([^a-z_]|$)' "$D/main.tf" || { echo "main.tf lit encore var.mysql_user ou var.mysql_user_pwd."; exit 1; }
[ "$(grep -Fc '${var.db_config.database}' "$D/main.tf")" -ge 2 ] || { echo "main.tf : les deux conteneurs doivent lire la base dans \${var.db_config.database}."; exit 1; }
grep -q 'db_config' "$D/secrets.auto.tfvars.sample" 2>/dev/null || { echo "Le .sample ne documente pas db_config."; exit 1; }
TF=$(command -v terraform || command -v tofu)
(cd "$D" && "$TF" plan -detailed-exitcode -no-color >/dev/null 2>&1); RC=$?
[ "$RC" = "0" ] || { echo "Le plan n'est pas vide (code $RC) : lancez terraform plan dans $D et comparez les valeurs."; exit 1; }
echo "La base est décrite par un objet, sans rien changer."
```

## 03.2 - Préfixer tous les noms avec des locals

<!-- goal: configure, observe -->

Les noms Docker (`db`, `wp`, `wp_net`) sont génériques : une seconde pile sur le même poste entrerait en collision. On leur donne un préfixe commun, calculé une fois. Ce n'est pas une entrée réglable de l'extérieur, comme une variable : c'est une valeur interne, une **local**, déclarée dans un bloc `locals` et lue par `local.<nom>`.

```hcl
locals {
  project     = "wp-lab"
  name_prefix = "${local.project}-${terraform.workspace}"
}
```

`terraform.workspace` est le nom de l'**espace de travail** courant, `default` tant que vous n'en créez pas d'autre : le préfixe vaut donc `wp-lab-default`. Il entre dans le préfixe pour qu'un second espace de travail, une recette par exemple, crée des conteneurs aux noms distincts au lieu d'entrer en collision avec les premiers.

🚧 **À écrire** : créez `~/byte-layers/terraform/wordpress/locals.tf` avec ce bloc. Puis, dans `main.tf` et `adminer.tf`, préfixez le `name` des six ressources nommées (réseau, deux volumes, trois conteneurs) : `name = "${local.name_prefix}-net"`, `"${local.name_prefix}-mysql-data"`, `"${local.name_prefix}-wp-data"`, `"${local.name_prefix}-db"`, `"${local.name_prefix}-wp"`, `"${local.name_prefix}-adminer"`. Les images gardent leur nom : c'est celui de l'image à télécharger.

📖 [Terraform : locals](https://developer.hashicorp.com/terraform/language/values/locals#define-locals) · [terraform.workspace](https://developer.hashicorp.com/terraform/language/state/workspaces#current-workspace-interpolation)

```hint
Six lignes `name = …` à modifier, chacune dans une interpolation `"${local.name_prefix}-…"`. `WORDPRESS_DB_HOST` fait déjà référence à `docker_container.db.name` : il suivra seul.
```

````solution
`locals.tf` :

```hcl
locals {
  project     = "wp-lab"
  name_prefix = "${local.project}-${terraform.workspace}"
}
```

`main.tf` (les lignes modifiées) :

```hcl
  name = "${local.name_prefix}-net"
  name = "${local.name_prefix}-mysql-data"
  name = "${local.name_prefix}-wp-data"
  name    = "${local.name_prefix}-db"
  name    = "${local.name_prefix}-wp"
```

`adminer.tf` (la ligne modifiée) :

```hcl
  name  = "${local.name_prefix}-adminer"
```
````

Demandez le plan, et lisez ce qu'il en coûte :

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

Le plan remplace chaque ressource renommée :

```text
  # docker_container.db must be replaced
      ~ name   = "db" -> "wp-lab-default-db" # forces replacement
...
  # docker_volume.mysql_data must be replaced
      ~ name        = "mysql_data" -> "wp-lab-default-mysql-data" # forces replacement
...
Plan: 6 to add, 0 to change, 6 to destroy.
```

Un nom Docker ne se change pas : chaque ressource renommée est **détruite puis recréée**. Pour les conteneurs, c'est une coupure courte. Pour les **volumes**, c'est la perte de leurs données : la base MySQL repartira vide. Si vous avez installé WordPress, ce site est perdu ; dans ce lab, on l'accepte. Appliquez :

```exec
terraform apply -auto-approve
```

`docker ps --filter name=wp-lab-default` montre les trois conteneurs sous leurs nouveaux noms. Laissez une minute à MySQL pour recréer sa base, puis [http://localhost:8888](http://localhost:8888) affiche de nouveau l'installeur.

> ⚖️ Sur une vraie base, ce plan se refuse : on renomme rarement une ressource qui porte des données, ou on migre d'abord les données. Le plan l'a dit avant que rien ne se passe : c'est son rôle.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'name_prefix' "$D/locals.tf" 2>/dev/null || { echo "Pas de local name_prefix dans locals.tf."; exit 1; }
for n in wp-lab-default-db wp-lab-default-wp wp-lab-default-adminer; do
  [ "$(docker inspect -f '{{.State.Running}}' $n 2>/dev/null)" = "true" ] || { echo "Le conteneur $n ne tourne pas : préfixez son name, puis terraform apply."; exit 1; }
done
docker volume inspect wp-lab-default-mysql-data >/dev/null 2>&1 || { echo "Le volume wp-lab-default-mysql-data n'existe pas."; exit 1; }
echo "Toutes les ressources portent le préfixe wp-lab-default."
```

## 03.3 - Renommer une ressource dans le code, sans la recréer

<!-- goal: configure, observe -->

🧪 **Expérience.** Le **nom Terraform** d'une ressource, la seconde partie de son adresse, est un autre sujet. Le conteneur WordPress s'appelle `docker_container.wordpress` dans le code, mais `wp` partout ailleurs. Renommez son bloc : `resource "docker_container" "wp" {`. Demandez le plan :

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

Terraform ne voit pas un renommage, mais une ressource qui part et une autre qui arrive :

```text
  # docker_container.wordpress will be destroyed
  # docker_container.wp will be created
Plan: 1 to add, 0 to change, 1 to destroy.
```

Pour lui, l'adresse `docker_container.wordpress` a disparu du code, donc il détruit ; `docker_container.wp` est nouvelle, donc il crée. Le conteneur Docker serait recréé pour rien. Un bloc **`moved`** lui dit que c'est la même ressource. Créez `~/byte-layers/terraform/wordpress/moved.tf` :

```hcl
moved {
  from = docker_container.wordpress
  to   = docker_container.wp
}
```

Demandez de nouveau le plan, avec le bloc `moved` en place :

```exec
terraform plan
```

Cette fois, Terraform reconnaît la ressource sous sa nouvelle adresse :

```text
  # docker_container.wordpress has moved to docker_container.wp
...
Plan: 0 to add, 0 to change, 0 to destroy.
```

Rien à détruire : Terraform renomme l'adresse dans le state, rien de plus. Appliquez :

```exec
terraform apply -auto-approve && terraform state list
```

`docker_container.wp` remplace `docker_container.wordpress` dans la liste. Le bloc `moved` peut rester : il ne coûte rien, et il servira à un collègue dont le state a encore l'ancienne adresse.

📖 [Le bloc moved](https://developer.hashicorp.com/terraform/language/block/moved#moved) · [Refactoring : renommer une ressource](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring#rename-a-resource)

```verify
D=~/byte-layers/terraform/wordpress
TF=$(command -v terraform || command -v tofu)
L=$(cd "$D" && "$TF" state list 2>/dev/null)
echo "$L" | grep -qx 'docker_container.wp' || { echo "Le state n'a pas docker_container.wp : renommez le bloc, ajoutez moved.tf, puis terraform apply."; exit 1; }
! echo "$L" | grep -qx 'docker_container.wordpress' || { echo "Le state a encore docker_container.wordpress."; exit 1; }
grep -Eq 'from *= *docker_container\.wordpress' "$D/moved.tf" 2>/dev/null || { echo "Pas de bloc moved depuis docker_container.wordpress dans moved.tf."; exit 1; }
echo "La ressource a changé d'adresse sans être recréée."
```

## Récap

- Une **variable** (`variable`, lue par `var.x`) paramètre la configuration ; son `type` est vérifié, son `default` la rend facultative. Un **output** expose une valeur après l'apply.
- Les valeurs viennent de `terraform.tfvars`, des `*.auto.tfvars`, de `-var-file`, de `-var` ou de `TF_VAR_…`. Les secrets vont dans un fichier **ignoré par Git**, documenté par un `.sample` versionné.
- `sensitive = true` **masque** l'affichage ; la valeur reste **en clair dans le state**.
- Un **objet** regroupe des valeurs liées ; une **local** calcule une valeur interne, réutilisée partout.
- Changer un nom Docker remplace la ressource (et vide un volume) ; changer une adresse Terraform se fait sans rien recréer, avec **`moved`**.

**Laissez la pile en place** : le lab [Boucler et factoriser avec des modules](https://byte-layers.com/fr/labs/terraform-hcl-loops-modules) la reprend. Pour une pause : `docker stop wp-lab-default-wp wp-lab-default-db wp-lab-default-adminer`.
