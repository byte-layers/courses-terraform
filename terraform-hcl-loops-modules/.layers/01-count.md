---
title: "01 - Plusieurs ressources avec count"
description: "Reprendre la pile paramétrée, créer trois conteneurs de travail à partir d'une liste de noms avec count et count.index, puis constater qu'en retirer un au milieu décale les suivants et les fait recréer."
---

Une ressource écrite une fois peut en créer plusieurs : c'est le rôle de l'argument `count`. On l'essaie sur des conteneurs de travail sans rôle dans la pile, faciles à créer et à jeter. 01.1 est un **support** ; 01.2 est un **objectif** ; 01.3 est une **expérience**.

## 01.1 - Reprendre la pile

Si vous avez fait le lab [Paramétrer une configuration Terraform](https://byte-layers.com/fr/labs/terraform-hcl-variables), la pile tourne encore, ou vous l'avez arrêtée avec `docker stop`. Relancez au besoin ses trois conteneurs, puis vérifiez que Terraform ne voit aucune différence entre le code et la réalité :

```exec
cd ~/byte-layers/terraform/wordpress && docker start wp-lab-default-db wp-lab-default-wp wp-lab-default-adminer && terraform plan
```

`No changes. Your infrastructure matches the configuration.` : c'est le point de départ voulu.

**Rattrapage**, si vous arrivez sans le lab précédent : la [page de rattrapage](https://github.com/byte-layers/courses-terraform/blob/main/stacks/terraform-essentials/RATTRAPAGE.md#lab-4) récupère ses fichiers et monte la pile ; elle s'ouvre dans un nouvel onglet : revenez ici ensuite.

```verify
D=~/byte-layers/terraform/wordpress
[ -f "$D/locals.tf" ] || { echo "Pas de locals.tf dans $D : suivez la page de rattrapage (lien en 01.1)."; exit 1; }
[ "$(docker inspect -f '{{.State.Running}}' wp-lab-default-wp 2>/dev/null)" = "true" ] || { echo "Le conteneur wp-lab-default-wp ne tourne pas : docker start, ou terraform apply dans $D."; exit 1; }
echo "La pile est là."
```

## 01.2 - Trois conteneurs depuis une liste

<!-- goal: configure, run -->

L'argument **`count`** se place dans n'importe quel bloc `resource`. Il reçoit un nombre ; Terraform crée autant d'**instances** de la ressource. Dans le bloc, **`count.index`** vaut le rang de l'instance : 0, 1, 2…

Le nombre vient souvent d'une **liste**. Une variable de type `list(string)` contient des textes dans un ordre ; `var.worker_names[1]` en lit l'élément de rang 1, le deuxième. La fonction **`length`** donne le nombre d'éléments.

🚧 **À écrire** : créez `~/byte-layers/terraform/wordpress/workers.tf` à partir de ce squelette.

```hcl
variable "worker_names" {
  description = "Les noms des conteneurs de travail"
  type        = list(string)
  default     = ["alpha", "beta", "gamma"]
}

resource "docker_image" "ubuntu" {
  name = "ubuntu:24.04"
}

resource "docker_container" "worker" {
  # TODO : count, le nombre d'éléments de la liste (fonction length)
  # TODO : name, le préfixe, un tiret, puis le nom de rang count.index
  image   = docker_image.ubuntu.image_id
  command = ["sleep", "infinity"]
}
```

📖 [Terraform : count](https://developer.hashicorp.com/terraform/language/meta-arguments/count#count-index) · [La fonction length](https://developer.hashicorp.com/terraform/language/functions/length)

```hint
`count = length(var.worker_names)` et `name = "${local.name_prefix}-${var.worker_names[count.index]}"`. Le préfixe est la local du lab précédent.
```

````solution
`workers.tf` (le conteneur) :

```hcl
resource "docker_container" "worker" {
  count   = length(var.worker_names)
  name    = "${local.name_prefix}-${var.worker_names[count.index]}"
  image   = docker_image.ubuntu.image_id
  command = ["sleep", "infinity"]
}
```
````

Appliquez : Terraform crée l'image, puis les trois instances du conteneur.

```exec
cd ~/byte-layers/terraform/wordpress && terraform apply
```

Le plan annonce `Plan: 4 to add` : l'image et trois conteneurs. Répondez `yes`. Chaque instance a une **adresse** faite du nom de la ressource et de son rang entre crochets ; le state les liste :

```exec
terraform state list
```

Parmi les ressources de la pile, il liste `docker_container.worker[0]`, `docker_container.worker[1]` et `docker_container.worker[2]`. Côté Docker, `docker ps --filter name=wp-lab-default-` montre `wp-lab-default-alpha`, `-beta` et `-gamma` à côté de la pile.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'count *= *length\(var\.worker_names\)' "$D/workers.tf" 2>/dev/null || { echo "workers.tf : count doit valoir length(var.worker_names)."; exit 1; }
for n in alpha beta gamma; do
  [ "$(docker inspect -f '{{.State.Running}}' wp-lab-default-$n 2>/dev/null)" = "true" ] || { echo "Le conteneur wp-lab-default-$n ne tourne pas : terraform apply, puis yes."; exit 1; }
done
TF=$(command -v terraform || command -v tofu)
(cd "$D" && "$TF" state list) | grep -qxF 'docker_container.worker[2]' || { echo "Le state n'a pas docker_container.worker[2] : la ressource est-elle en count ?"; exit 1; }
echo "Trois conteneurs, trois adresses par rang."
```

## 01.3 - Retirer celui du milieu

<!-- goal: configure, observe -->

🧪 **Expérience.** Le conteneur `beta` ne sert plus. Dans `workers.tf`, retirez `"beta"` de la valeur par défaut, qui devient `["alpha", "gamma"]`, puis demandez le plan :

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

On attend une seule suppression ; le plan en annonce davantage :

```text
  # docker_container.worker[1] must be replaced
      ~ name   = "wp-lab-default-beta" -> "wp-lab-default-gamma" # forces replacement
...
  # docker_container.worker[2] will be destroyed
...
Plan: 1 to add, 0 to change, 2 to destroy.
```

Avec `count`, une instance est identifiée par son **rang**, pas par son nom. `gamma` est passé du rang 2 au rang 1 : pour Terraform, l'instance `[1]` change de nom, ce qui la recrée, et l'instance `[2]` n'existe plus. Retirer un élément au milieu d'une liste décale tous les suivants. Ici, ce sont des conteneurs vides ; sur des disques ou des bases, ce serait une perte de données.

**N'appliquez pas** : remettez `"beta"` dans la liste, entre `"alpha"` et `"gamma"`, puis vérifiez que le plan est de nouveau vide :

```exec
terraform plan
```

`No changes.` : le code et la réalité concordent de nouveau.

> ⚖️ `count` reste le bon outil pour un nombre d'instances **identiques** (trois répliques) ou pour une ressource présente ou absente (étape 03). Dès que les instances ont une identité, un nom, on les adresse par clé : c'est l'étape suivante.

```verify
D=~/byte-layers/terraform/wordpress
TF=$(command -v terraform || command -v tofu)
OUT=$(cd "$D" && "$TF" plan -detailed-exitcode -no-color 2>&1); RC=$?
[ "$RC" = "0" ] || { echo "Le plan n'est pas vide (code $RC) : remettez \"beta\" entre \"alpha\" et \"gamma\" dans worker_names, sans appliquer."; exit 1; }
[ "$(docker inspect -f '{{.State.Running}}' wp-lab-default-beta 2>/dev/null)" = "true" ] || { echo "wp-lab-default-beta ne tourne plus : avez-vous appliqué le retrait ? Remettez \"beta\" puis terraform apply."; exit 1; }
echo "beta est toujours là, la liste a retrouvé son ordre."
```
