---
title: "03 - Lire le graphe, ajouter Adminer"
description: "Afficher avec terraform graph le graphe de dépendances que Terraform déduit des références, puis ajouter un conteneur Adminer dans un fichier à part et l'ouvrir dans le navigateur."
---

Terraform a créé sept ressources dans le bon ordre sans qu'on le lui dise. 03.1 est une **expérience** qui montre comment ; 03.2 est un **objectif** : ajouter une ressource à une pile qui tourne.

## 03.1 - Le graphe de dépendances

<!-- goal: observe -->

🧪 **Expérience.** `terraform graph` écrit le graphe que Terraform construit à partir des références, au format DOT, un format texte de description de graphes :

```exec
cd ~/byte-layers/terraform/wordpress && terraform graph
```

Le texte se lit déjà : chaque ligne `A -> B` dit « A dépend de B ».

```text
digraph G {
  rankdir = "RL";
  ...
  "docker_container.db" -> "docker_image.mysql";
  "docker_container.db" -> "docker_network.wp_net";
  "docker_container.db" -> "docker_volume.mysql_data";
  "docker_container.wordpress" -> "docker_container.db";
  "docker_container.wordpress" -> "docker_image.wordpress";
  "docker_container.wordpress" -> "docker_volume.wp_data";
}
```

Pour le voir dessiné, copiez toute la sortie, de `digraph` à la dernière accolade, et collez-la dans [GraphvizOnline](https://dreampuf.github.io/GraphvizOnline/), une page qui dessine le DOT dans le navigateur. Si l'outil Graphviz est installé sur votre poste, `terraform graph | dot -Tpng > graph.png` fait la même image.

Le dessin est un **DAG** (graphe orienté sans cycle) : les images, les volumes et le réseau ne dépendent de rien, d'où leur création en parallèle ; `db` vient après, `wordpress` en dernier. Vous ne voyez pas de flèche de `wordpress` vers `wp_net` : elle passe par `db`, qui en dépend déjà, et le graphe n'affiche pas les flèches qu'on peut déduire. À la destruction, Terraform parcourt le graphe dans l'autre sens.

> ⚖️ Le graphe se déduit des **références**. Une dépendance qui n'apparaît dans aucun argument (un conteneur qui doit attendre un autre sans le nommer) se déclare avec l'argument `depends_on`. On le réserve à ces cas : une référence dit pourquoi, `depends_on` seulement que.

📖 [terraform graph](https://developer.hashicorp.com/terraform/cli/commands/graph) · [depends_on](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on)

```acknowledge
J'ai lu le graphe : les références décident de l'ordre
```

## 03.2 - Ajouter Adminer

<!-- goal: configure, run -->

**Adminer** est une page web d'administration de bases de données. On l'ajoute à la pile dans un fichier à part, `adminer.tf` : Terraform lit tous les `.tf` du dossier, et un fichier par brique se retire facilement.

🚧 **À écrire** : créez `~/byte-layers/terraform/wordpress/adminer.tf` avec une image `adminer:5.5.1` et un conteneur `adminer`. Il publie son port interne 8080 sur le port **8081** de votre poste (8080 est souvent déjà pris), et rejoint le réseau `wp_net` pour joindre `db`.

```hcl
resource "docker_image" "adminer" {
  name = "adminer:5.5.1"
}

resource "docker_container" "adminer" {
  name  = "adminer"
  # TODO : image, par référence à l'image ci-dessus
  # TODO : un bloc ports, vers le port 8081 du poste
  # TODO : un bloc networks_advanced, pour joindre db
}
```

📖 [docker_container : ports](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/container#nested-schema-for-ports) · [Image adminer](https://hub.docker.com/_/adminer)

```hint
Le même motif que `wordpress` : `image = docker_image.adminer.image_id`, un bloc `ports` avec `internal = 8080` et `external = 8081`, un bloc `networks_advanced` avec `name = docker_network.wp_net.name`.
```

````solution
`adminer.tf` :

```hcl
resource "docker_image" "adminer" {
  name = "adminer:5.5.1"
}

resource "docker_container" "adminer" {
  name  = "adminer"
  image = docker_image.adminer.image_id

  ports {
    internal = 8080
    external = 8081
  }

  networks_advanced {
    name = docker_network.wp_net.name
  }
}
```
````

Appliquez la configuration complétée ; seul Adminer est nouveau :

```exec
cd ~/byte-layers/terraform/wordpress && terraform apply
```

Le plan annonce `Plan: 2 to add, 0 to change, 0 to destroy.` : seules les deux nouvelles ressources ; les sept autres existent déjà, le state le sait. Répondez `yes`, puis ouvrez [http://localhost:8081](http://localhost:8081). Connectez-vous avec le système **MySQL**, le serveur `db`, l'utilisateur `wp_user`, le mot de passe `wp_password` et la base `wordpress` : la base que WordPress a préparée s'affiche.

Ajouter une brique, c'est ajouter un bloc et lancer `apply` : le state suit.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'resource *"docker_container" *"adminer"' "$D/adminer.tf" 2>/dev/null || { echo "Pas de conteneur adminer dans $D/adminer.tf."; exit 1; }
[ "$(docker inspect -f '{{.State.Running}}' adminer 2>/dev/null)" = "true" ] || { echo "Le conteneur adminer ne tourne pas : lancez terraform apply."; exit 1; }
docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' adminer 2>/dev/null | grep -qw wp_net || { echo "Le conteneur adminer n'est pas sur le réseau wp_net : il ne joindra pas db."; exit 1; }
C=$(curl -s -o /dev/null -w '%{http_code}' http://localhost:8081/ 2>/dev/null)
[ "$C" = "200" ] || { echo "http://localhost:8081 répond « $C » : le port 8081 est-il libre ?"; exit 1; }
echo "Adminer répond sur le port 8081."
```

## Récap

- Le provider **`kreuzwerker/docker`** gère `docker_image`, `docker_container`, `docker_volume` et `docker_network` ; sa version s'écrit avec une contrainte (`~> 4.7`) et le lock file fixe la version exacte.
- Une **référence** (`docker_image.mysql.image_id`, `${docker_container.db.name}`) relie deux ressources et crée une **dépendance implicite** ; `terraform graph` montre le graphe qui en découle, et donc l'ordre.
- Un **bloc imbriqué** (`volumes`, `ports`, `networks_advanced`) se répète, sans `=`.
- Le plan dit le coût de chaque changement : `update in-place` (« 1 to change ») ou `-/+ … forces replacement`.
- Les mots de passe sont encore en clair dans `main.tf` : c'est le premier problème que règle le lab [Paramétrer une configuration Terraform](https://byte-layers.com/fr/labs/terraform-hcl-variables).

Pour lire un plan et un graphe en détail, le bit [Lire un plan Terraform et son graphe de dépendances](https://byte-layers.com/fr/bits/terraform-plan-and-graph).

**Laissez la pile en place** : le lab suivant la reprend. Si vous faites une pause, arrêtez les conteneurs sans rien détruire avec `docker stop wp db adminer`, et relancez-les avec `docker start db wp adminer`. Pour tout supprimer : `terraform destroy` dans `~/byte-layers/terraform/wordpress`.
