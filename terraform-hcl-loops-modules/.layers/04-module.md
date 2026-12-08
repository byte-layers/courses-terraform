---
title: "04 - Un module, deux environnements"
description: "Ranger la pile WordPress dans un module local, lire l'erreur d'init quand le module ne déclare pas son provider, appeler le module deux fois pour obtenir un environnement de review et un de staging isolés, puis les détruire."
---

Un **module** est un dossier de fichiers `.tf` qu'une autre configuration appelle, comme une fonction : il reçoit des **entrées** (ses variables) et rend des **sorties** (ses outputs). Votre dossier de travail est déjà un module, le module **racine**. On va déplacer la pile dans un sous-dossier, puis l'appeler deux fois. 04.1 est un **support** ; 04.2 un **objectif** ; 04.3 une **expérience** ; 04.4 un **objectif**, à écrire sans squelette ; 04.5 un **support**.

## 04.1 - Garder les images, puis détruire la pile

Toutes les adresses de la pile vont changer : `docker_container.db` deviendra `module.wp_review.docker_container.db`. On repart donc d'une pile détruite, ce qui coûte une base vide, sans importance ici.

Un `destroy` supprime aussi les images, ressources gérées comme les autres : près de 1 Go à retélécharger. L'argument **`keep_locally = true`** d'une `docker_image` demande au provider de laisser l'image dans Docker quand la ressource est détruite.

🚧 **À écrire** : dans `main.tf`, ajoutez `keep_locally = true` à la ressource `docker_image.imgs`, sous `name`.

📖 [docker_image : keep_locally](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/image#keep_locally-1)

Appliquez ce réglage, puis détruisez la pile :

```exec
cd ~/byte-layers/terraform/wordpress && terraform apply -auto-approve && terraform destroy
```

L'apply ne change que le réglage des deux images (`update in-place`). Le `destroy` annonce `Plan: 0 to add, 0 to change, 7 to destroy.` ; répondez `yes`. `docker image ls mysql` montre que l'image `mysql:8.4` est restée.

> ⚖️ Sur une vraie infrastructure, on ne détruit pas pour restructurer : des blocs `moved` de `docker_container.db` vers `module.wp_review.docker_container.db`, un par ressource, déplacent les adresses sans rien recréer, comme à l'étape 02.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'keep_locally *= *true' "$D/main.tf" 2>/dev/null || { echo "main.tf : ajoutez keep_locally = true à docker_image.imgs."; exit 1; }
! docker inspect wp-lab-default-wp >/dev/null 2>&1 || { echo "wp-lab-default-wp existe encore : terraform destroy, puis yes."; exit 1; }
docker image inspect mysql:8.4 >/dev/null 2>&1 || { echo "L'image mysql:8.4 a été supprimée : keep_locally n'était pas appliqué avant le destroy. Lancez docker pull mysql:8.4 wordpress:7.1-apache, puis relancez la vérification."; exit 1; }
echo "La pile est détruite, les images sont gardées."
```

## 04.2 - La pile dans un module

<!-- goal: configure -->

Un module local est un simple dossier, appelé par un bloc **`module`** :

```hcl
module "wp_review" {
  source      = "./modules/wordpress" # le dossier du module
  name_prefix = "review"              # une entrée : une variable du module
}
```

| Élément | Rôle |
|---|---|
| `module "wp_review"` | le nom de cet **appel** ; les ressources créées ont des adresses `module.wp_review.…` |
| `source` | où est le module : un chemin local commençant par `./`, ou une adresse du registre |
| les autres arguments | les **entrées** : une valeur pour chaque variable du module (obligatoire si elle n'a pas de `default`) |

Un output du module se lit depuis la racine par `module.<nom>.<output>`. Le module ne voit que ses entrées : ni les variables, ni les locals de la racine.

Déplacez les fichiers de la pile dans le dossier du module, et supprimez ceux qui ne servent plus :

```exec
cd ~/byte-layers/terraform/wordpress && mkdir -p modules/wordpress && mv main.tf adminer.tf locals.tf variables.tf modules/wordpress/ && rm moved.tf outputs.tf
```

🔍 **Comprendre la commande**

| Morceau | Rôle |
|---|---|
| `mkdir -p modules/wordpress` | crée le dossier du module, et `modules/` au passage |
| `mv … modules/wordpress/` | déplace les quatre fichiers de la pile dans le module |
| `rm moved.tf outputs.tf` | les `moved` visent des adresses qui n'existeront plus ; les outputs seront réécrits |
| `&&` | chaque commande ne part que si la précédente a réussi |

Restent à la racine `providers.tf`, le fichier de secrets et son `.sample`, `.gitignore`.

🚧 **À écrire** : le module, puis la racine.

1. Dans `modules/wordpress/variables.tf`, ajoutez l'entrée du préfixe, en tête :

```hcl
variable "name_prefix" {
  description = "Préfixe des noms Docker de cet environnement"
  type        = string
}
```

2. Dans `modules/wordpress/main.tf` et `modules/wordpress/adminer.tf`, remplacez chaque `local.name_prefix` par `var.name_prefix` (six occurrences ; la fonction « Remplacer » de l'éditeur le fait d'un coup).
3. Dans `modules/wordpress/locals.tf`, supprimez les lignes `project` et `name_prefix` : ne reste que `db_env`.
4. Créez `modules/wordpress/outputs.tf`, la sortie du module :

```hcl
output "url" {
  description = "Adresse de ce WordPress"
  # TODO : value, http://localhost: suivi du port reçu en entrée
}
```

5. À la racine, créez `~/byte-layers/terraform/wordpress/variables.tf` avec les deux variables dont la racine a encore besoin, pour les passer au module : copiez les blocs `db_config` et `mysql_root_pwd` de `modules/wordpress/variables.tf`.
6. À la racine, créez `~/byte-layers/terraform/wordpress/main.tf`, l'appel du module :

```hcl
module "wp_review" {
  source         = "./modules/wordpress"
  name_prefix    = "review"
  wp_port        = 8888
  with_adminer   = true
  # TODO : db_config et mysql_root_pwd, les variables de la racine
}
```

7. À la racine, créez `~/byte-layers/terraform/wordpress/outputs.tf` :

```hcl
output "review_url" {
  description = "Adresse du WordPress de review"
  # TODO : value, l'output url du module wp_review
}
```

📖 [Terraform : le bloc module](https://developer.hashicorp.com/terraform/language/block/module#source) · [Utiliser les outputs d'un module](https://developer.hashicorp.com/terraform/language/expressions/references#child-module-outputs)

```hint
Dans le module, `value = "http://localhost:${var.wp_port}"`. Dans l'appel, `db_config = var.db_config` et `mysql_root_pwd = var.mysql_root_pwd`. À la racine, `value = module.wp_review.url`.
```

````solution
`modules/wordpress/outputs.tf` :

```hcl
output "url" {
  description = "Adresse de ce WordPress"
  value       = "http://localhost:${var.wp_port}"
}
```

`main.tf` (à la racine) :

```hcl
module "wp_review" {
  source         = "./modules/wordpress"
  name_prefix    = "review"
  wp_port        = 8888
  with_adminer   = true
  db_config      = var.db_config
  mysql_root_pwd = var.mysql_root_pwd
}
```

`outputs.tf` (à la racine) :

```hcl
output "review_url" {
  description = "Adresse du WordPress de review"
  value       = module.wp_review.url
}
```
````

```verify
D=~/byte-layers/terraform/wordpress
M=$D/modules/wordpress
for f in main.tf adminer.tf locals.tf variables.tf outputs.tf; do
  [ -f "$M/$f" ] || { echo "Il manque modules/wordpress/$f."; exit 1; }
done
grep -Eq 'variable *"name_prefix"' "$M/variables.tf" || { echo "modules/wordpress/variables.tf : il manque la variable name_prefix."; exit 1; }
! grep -q 'local\.name_prefix' "$M/main.tf" "$M/adminer.tf" || { echo "Le module utilise encore local.name_prefix : remplacez-le par var.name_prefix."; exit 1; }
grep -Eq 'module *"wp_review"' "$D/main.tf" 2>/dev/null || { echo "main.tf (racine) : il manque le bloc module \"wp_review\"."; exit 1; }
grep -Eq 'module\.wp_review\.url' "$D/outputs.tf" 2>/dev/null || { echo "outputs.tf (racine) : review_url doit valoir module.wp_review.url."; exit 1; }
echo "Le module et son appel sont écrits."
```

## 04.3 - Le piège des providers du module

<!-- goal: configure, observe -->

🧪 **Expérience.** Un nouveau module s'installe avec `terraform init`, comme un provider. Lancez-le :

```exec
cd ~/byte-layers/terraform/wordpress && terraform init
```

L'init échoue, et son message donne déjà la piste :

```text
Error: Failed to query available provider packages

Could not retrieve the list of available versions for provider
hashicorp/docker: provider registry registry.terraform.io does not have a
provider named registry.terraform.io/hashicorp/docker

Did you intend to use kreuzwerker/docker? If so, you must specify that source
address in each module which requires that provider.
```

Le module utilise des ressources `docker_…`, mais ne dit pas de quel provider elles viennent. Sans indication, Terraform suppose l'éditeur par défaut, **`hashicorp/docker`**, qui n'existe pas. Le bloc `required_providers` de la racine ne vaut que pour la racine : **chaque module déclare ses providers**. La configuration du provider (`provider "docker" {}`), elle, reste à la racine et se transmet au module.

🚧 **À écrire** : créez `modules/wordpress/versions.tf`.

```hcl
terraform {
  required_providers {
    docker = {
      # TODO : source, le provider docker de kreuzwerker
    }
  }
}
```

📖 [Les providers dans un module](https://developer.hashicorp.com/terraform/language/modules/develop/providers#provider-version-constraints-in-modules)

```hint
`source = "kreuzwerker/docker"`. Pas de `version` ici : la contrainte reste à la racine, et un module réutilisable donne au plus une version minimale.
```

````solution
`modules/wordpress/versions.tf` :

```hcl
terraform {
  required_providers {
    docker = {
      source = "kreuzwerker/docker"
    }
  }
}
```
````

Relancez l'init, qui trouve maintenant le bon provider, puis appliquez :

```exec
terraform init && terraform apply
```

L'init lit `Initializing modules... - wp_review in modules/wordpress`. Le plan crée les ressources sous leurs nouvelles adresses, comme `module.wp_review.docker_container.db`, et se termine par `Changes to Outputs: + review_url = "http://localhost:8888"`. Répondez `yes`. Laissez une minute à MySQL pour créer sa base : [http://localhost:8888](http://localhost:8888) affiche l'installation de WordPress, et [http://localhost:8081](http://localhost:8081) Adminer.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'source *= *"kreuzwerker/docker"' "$D/modules/wordpress/versions.tf" 2>/dev/null || { echo "modules/wordpress/versions.tf : il manque source = \"kreuzwerker/docker\"."; exit 1; }
for n in review-db review-wp review-adminer; do
  [ "$(docker inspect -f '{{.State.Running}}' $n 2>/dev/null)" = "true" ] || { echo "Le conteneur $n ne tourne pas : terraform init, puis terraform apply."; exit 1; }
done
TF=$(command -v terraform || command -v tofu)
U=$(cd "$D" && "$TF" output -raw review_url 2>/dev/null)
[ "$U" = "http://localhost:8888" ] || { echo "terraform output ne donne pas review_url = http://localhost:8888 (trouvé : « $U »)."; exit 1; }
echo "L'environnement de review tourne, créé par le module."
```

## 04.4 - Un second environnement

<!-- goal: configure, run, observe -->

C'est ici que le module rapporte : un second environnement complet, avec son réseau, ses volumes et sa base, tient en quelques lignes.

🚧 **À écrire**, sans squelette : un environnement `staging`, à côté de `review`.

- Dans `main.tf` à la racine, un second appel du module, nommé `wp_staging`, avec le préfixe `staging`, le port `8889` et sans Adminer.
- Dans `outputs.tf` à la racine, un output `staging_url` qui donne son adresse.

```hint
Recopiez le bloc `wp_review` ; changez son nom, `name_prefix` et `wp_port`, et retirez la ligne `with_adminer` (sa valeur par défaut est `false`). L'output lit `module.wp_staging.url`.
```

````solution
`main.tf` (le second appel) :

```hcl
module "wp_staging" {
  source         = "./modules/wordpress"
  name_prefix    = "staging"
  wp_port        = 8889
  db_config      = var.db_config
  mysql_root_pwd = var.mysql_root_pwd
}
```

`outputs.tf` (le second output) :

```hcl
output "staging_url" {
  description = "Adresse du WordPress de staging"
  value       = module.wp_staging.url
}
```
````

Un nouvel appel de module s'installe lui aussi : `terraform init` d'abord, puis l'apply.

```exec
cd ~/byte-layers/terraform/wordpress && terraform init && terraform apply
```

Le plan crée sept ressources de plus, toutes sous `module.wp_staging`, et ne touche à rien de `review`. Répondez `yes`, puis lisez les deux adresses :

```exec
terraform output
```

`review_url = "http://localhost:8888"` et `staging_url = "http://localhost:8889"`. Chaque environnement a son réseau, ses volumes et sa base : `docker network ls --filter name=-net` montre `review-net` et `staging-net`. Après la minute de MySQL, [http://localhost:8889](http://localhost:8889) affiche une seconde installation de WordPress, indépendante de la première.

> ⚖️ Le module fixe le port d'Adminer à 8081 : deux environnements avec Adminer se disputeraient ce port. Ce qui varie d'un environnement à l'autre doit devenir une entrée du module, comme `wp_port`.

> ⚖️ Le module évite de recopier la pile ; les deux environnements partagent cependant le même state, et un `destroy` les emporte ensemble. Séparer les states (un dossier, ou un workspace, par environnement) est un autre sujet, traité après le lab sur le state partagé.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'module *"wp_staging"' "$D/main.tf" 2>/dev/null || { echo "main.tf : il manque le bloc module \"wp_staging\"."; exit 1; }
for n in staging-db staging-wp; do
  [ "$(docker inspect -f '{{.State.Running}}' $n 2>/dev/null)" = "true" ] || { echo "Le conteneur $n ne tourne pas : terraform init, puis terraform apply."; exit 1; }
done
! docker inspect staging-adminer >/dev/null 2>&1 || { echo "staging-adminer existe : le staging ne doit pas avoir Adminer."; exit 1; }
TF=$(command -v terraform || command -v tofu)
U=$(cd "$D" && "$TF" output -raw staging_url 2>/dev/null)
[ "$U" = "http://localhost:8889" ] || { echo "terraform output ne donne pas staging_url = http://localhost:8889 (trouvé : « $U »)."; exit 1; }
echo "Deux environnements, un seul module."
```

## 04.5 - Détruire les deux environnements

Le lab suivant repart d'une seule instance. Détruisez tout :

```exec
cd ~/byte-layers/terraform/wordpress && terraform destroy
```

Le plan annonce `Plan: 0 to add, 0 to change, 16 to destroy.` ; répondez `yes`. Grâce à `keep_locally`, les images de MySQL et de WordPress restent dans Docker pour le lab suivant ; celle d'Adminer, petite, est supprimée.

```verify
for n in review-wp staging-wp review-db staging-db; do
  ! docker inspect $n >/dev/null 2>&1 || { echo "$n existe encore : terraform destroy dans ~/byte-layers/terraform/wordpress, puis yes."; exit 1; }
done
echo "Les deux environnements sont détruits."
```

## Récap

- **`count`** crée N instances adressées par rang (`[0]`, `[1]`) ; retirer un élément au milieu décale les suivants, qui sont recréés.
- **`for_each`** crée une instance par élément d'un ensemble (`toset`) ou d'une map, adressée par clé (`["alpha"]`) ; `each.key` et `each.value` lisent l'élément. Passer de l'un à l'autre se fait sans rien recréer, avec `moved`.
- **`condition ? a : b`** dans `count` rend une ressource optionnelle ; l'expression **`for`** construit une liste ou une map à partir d'une autre.
- Un **module** est un dossier appelé par un bloc `module` : `source`, des entrées, des outputs lus par `module.<nom>.<output>`. Chaque module déclare ses providers dans `required_providers` ; leur configuration reste à la racine.
- Un module appelé deux fois avec des entrées différentes donne deux environnements séparés (réseau, volumes, base), qui partagent encore le state.

Le lab [Ranger le state dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-state) reprend le module, et met le state à l'abri pour le partager avec une équipe.
