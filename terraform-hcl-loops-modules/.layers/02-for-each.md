---
title: "02 - Adresser par clé avec for_each"
description: "Passer les conteneurs de travail de count à for_each sans les recréer grâce à des blocs moved, refaire le retrait de celui du milieu, puis charger les images de la pile depuis une map."
---

`for_each` crée lui aussi plusieurs instances, mais il les identifie par une **clé** au lieu d'un rang. 02.1 est un **objectif**, 02.2 une **expérience**, 02.3 un **objectif**.

## 02.1 - De count à for_each, sans rien recréer

<!-- goal: configure, observe -->

L'argument **`for_each`** reçoit un **ensemble** de textes (un `set`) ou une **map**. Il crée une instance par élément ; dans le bloc, **`each.key`** vaut la clé de l'instance, et **`each.value`** sa valeur (pour un ensemble, les deux sont égales). La fonction **`toset`** transforme une liste en ensemble : `toset(var.worker_names)`.

L'adresse d'une instance devient `docker_container.worker["alpha"]`, avec la clé entre guillemets.

🚧 **À écrire** : dans `workers.tf`, remplacez `count` par `for_each`.

```hcl
resource "docker_container" "worker" {
  # TODO : for_each, la liste des noms changée en ensemble (fonction toset)
  # TODO : name, le préfixe, un tiret, puis la clé de l'instance (each.key)
  image    = docker_image.ubuntu.image_id
  command  = ["sleep", "infinity"]
}
```

📖 [Terraform : for_each](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each#each-key) · [La fonction toset](https://developer.hashicorp.com/terraform/language/functions/toset)

```hint
`for_each = toset(var.worker_names)` et `name = "${local.name_prefix}-${each.key}"`. `count.index` n'existe plus dans ce bloc.
```

````solution
`workers.tf` (le conteneur) :

```hcl
resource "docker_container" "worker" {
  for_each = toset(var.worker_names)
  name     = "${local.name_prefix}-${each.key}"
  image    = docker_image.ubuntu.image_id
  command  = ["sleep", "infinity"]
}
```
````

Demandez le plan, sans appliquer : il faut d'abord lire ce qu'il prévoit.

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

Les noms Docker n'ont pas changé, et pourtant Terraform veut tout recréer :

```text
  # docker_container.worker[0] will be destroyed
...
  # docker_container.worker["alpha"] will be created
...
Plan: 3 to add, 0 to change, 3 to destroy.
```

Les adresses ont changé : `worker[0]` a disparu du code, `worker["alpha"]` y est apparu. C'est le cas du lab précédent, quand une ressource avait été renommée, et il se règle de la même façon : un bloc `moved` par instance.

🚧 **À écrire** : à la fin de `workers.tf`, ajoutez trois blocs `moved`, de `worker[0]` vers `worker["alpha"]`, puis `[1]` vers `"beta"` et `[2]` vers `"gamma"`. Le premier :

```hcl
moved {
  from = docker_container.worker[0]
  to   = docker_container.worker["alpha"]
}
```

📖 [Refactoring : passer de count à for_each](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring#enable-count-or-for_each-for-a-resource)

````solution
`workers.tf` (les deux autres blocs) :

```hcl
moved {
  from = docker_container.worker[1]
  to   = docker_container.worker["beta"]
}

moved {
  from = docker_container.worker[2]
  to   = docker_container.worker["gamma"]
}
```
````

Demandez de nouveau le plan, puis appliquez-le s'il ne détruit rien :

```exec
terraform plan && terraform apply -auto-approve
```

Le plan lit `docker_container.worker[0] has moved to docker_container.worker["alpha"]` pour chacun, et `Plan: 0 to add, 0 to change, 0 to destroy.` : l'apply ne fait que renommer les adresses dans le state.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'for_each *= *toset\(var\.worker_names\)' "$D/workers.tf" 2>/dev/null || { echo "workers.tf : for_each doit valoir toset(var.worker_names)."; exit 1; }
TF=$(command -v terraform || command -v tofu)
L=$(cd "$D" && "$TF" state list)
echo "$L" | grep -qxF 'docker_container.worker["beta"]' || { echo "Le state n'a pas docker_container.worker[\"beta\"] : ajoutez les blocs moved, puis terraform apply."; exit 1; }
! echo "$L" | grep -qxF 'docker_container.worker[1]' || { echo "Le state a encore docker_container.worker[1]."; exit 1; }
echo "Les conteneurs sont adressés par clé, sans avoir été recréés."
```

## 02.2 - Retirer celui du milieu, par clé

<!-- goal: configure, observe -->

🧪 **Expérience.** Refaites le geste de l'étape 01 : retirez `"beta"` de `worker_names`, puis demandez le plan :

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

Cette fois, une seule ligne de destruction :

```text
  # docker_container.worker["beta"] will be destroyed
...
Plan: 0 to add, 0 to change, 1 to destroy.
```

`gamma` garde sa clé, donc son adresse : rien ne se décale. Remettez `"beta"` dans la liste sans appliquer ; le plan redevient vide.

```verify
D=~/byte-layers/terraform/wordpress
TF=$(command -v terraform || command -v tofu)
OUT=$(cd "$D" && "$TF" plan -detailed-exitcode -no-color 2>&1); RC=$?
[ "$RC" = "0" ] || { echo "Le plan n'est pas vide (code $RC) : remettez \"beta\" dans worker_names, sans appliquer."; exit 1; }
echo "La liste est de nouveau complète."
```

## 02.3 - Les images depuis une map

<!-- goal: configure -->

Les deux images de la pile sont deux blocs presque identiques. Une variable de type **`map(string)`** associe des clés à des textes : ici, le rôle de chaque image et son nom. Avec `for_each` sur une map, `each.key` vaut la clé (`mysql`) et `each.value` la valeur (`mysql:8.4`).

🚧 **À écrire** : dans `main.tf`, remplacez les deux blocs `docker_image` par ce qui suit (la variable reste à côté de la seule ressource qui l'utilise, pour lire l'ensemble d'un coup d'œil), puis mettez à jour les deux références des conteneurs : `docker_image.imgs["mysql"].image_id` pour `db`, `docker_image.imgs["wordpress"].image_id` pour `wp`.

```hcl
variable "images" {
  description = "Les images de la pile, par rôle"
  type        = map(string)
  default = {
    mysql     = "mysql:8.4"
    wordpress = "wordpress:7.1-apache"
  }
}

resource "docker_image" "imgs" {
  # TODO : for_each, la map des images
  # TODO : name, la valeur de l'instance (each.value)
}
```

Les images changent d'adresse : dans `moved.tf`, ajoutez deux blocs `moved`, de `docker_image.mysql` vers `docker_image.imgs["mysql"]`, et de `docker_image.wordpress` vers `docker_image.imgs["wordpress"]`. Sans eux, Terraform supprimerait et retéléchargerait près de 1 Go d'images.

📖 [for_each avec une map](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each#each-value) · [Le type map](https://developer.hashicorp.com/terraform/language/expressions/type-constraints#map)

```hint
`for_each = var.images` et `name = each.value`. La référence s'écrit avec la clé entre guillemets et entre crochets : `image = docker_image.imgs["mysql"].image_id`.
```

````solution
`main.tf` (la ressource) :

```hcl
resource "docker_image" "imgs" {
  for_each = var.images
  name     = each.value
}
```

`main.tf` (la référence, dans le conteneur `db`) :

```hcl
  image   = docker_image.imgs["mysql"].image_id
```

`main.tf` (la référence, dans le conteneur `wp`) :

```hcl
  image   = docker_image.imgs["wordpress"].image_id
```

`moved.tf` (les deux blocs ajoutés) :

```hcl
moved {
  from = docker_image.mysql
  to   = docker_image.imgs["mysql"]
}

moved {
  from = docker_image.wordpress
  to   = docker_image.imgs["wordpress"]
}
```
````

Demandez le plan, puis appliquez-le s'il ne détruit rien :

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan && terraform apply -auto-approve
```

Deux lignes `has moved to`, `Plan: 0 to add, 0 to change, 0 to destroy.` : la pile n'a pas bougé.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'for_each *= *var\.images' "$D/main.tf" 2>/dev/null || { echo "main.tf : la ressource imgs doit porter for_each = var.images."; exit 1; }
TF=$(command -v terraform || command -v tofu)
L=$(cd "$D" && "$TF" state list)
echo "$L" | grep -qxF 'docker_image.imgs["mysql"]' || { echo "Le state n'a pas docker_image.imgs[\"mysql\"] : ajoutez les blocs moved, puis terraform apply."; exit 1; }
! echo "$L" | grep -qxF 'docker_image.mysql' || { echo "Le state a encore docker_image.mysql."; exit 1; }
OUT=$(cd "$D" && "$TF" plan -detailed-exitcode -no-color 2>&1); RC=$?
[ "$RC" = "0" ] || { echo "Le plan n'est pas vide (code $RC) : terraform apply."; exit 1; }
echo "Les images viennent d'une map."
```
