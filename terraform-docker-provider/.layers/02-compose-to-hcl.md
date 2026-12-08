---
title: "02 - Traduire une pile compose en Terraform"
description: "Lire le compose.yaml d'une pile WordPress + MySQL, en écrire la traduction HCL (images, réseau, volumes, conteneurs db et wordpress), puis la monter et ouvrir l'installeur de WordPress."
---

Un `compose.yaml` et une configuration Terraform peuvent décrire la même intention : quelles images, quels conteneurs, reliés par quel réseau, avec quels volumes. L'étape 01 a montré les briques une à une ; on les assemble maintenant. Traduire l'un en l'autre est le meilleur moyen de manipuler les ressources Docker de Terraform sur une pile qu'on connaît. 02.1 est un **support** ; 02.2 à 02.4 sont des **objectifs**.

> 💡 **Remarque.** En entreprise, on ne remplace pas Compose par Terraform pour faire tourner une application sur un poste : chacun son rôle. Cet exercice sert à apprendre les ressources ; la vraie valeur de Terraform apparaît quand il crée l'infrastructure elle-même, chez un fournisseur de cloud.

## 02.1 - Lire la pile de départ

La pile fait tourner **WordPress**, un logiciel de site web écrit en PHP, et la base de données **MySQL** dont il a besoin. Préparez son dossier :

```exec
mkdir -p ~/byte-layers/terraform/wordpress && cd ~/byte-layers/terraform/wordpress
```

Écrivez-y le `compose.yaml` d'origine, pour l'avoir sous les yeux pendant la traduction ; il ne sera jamais lancé :

```exec
cat > ~/byte-layers/terraform/wordpress/compose.yaml <<'EOF'
volumes:
  mysql_data: {}
  wp_data: {}
networks:
  wp_net: {}
services:
  db:
    image: mysql:8.4
    restart: always
    environment:
      MYSQL_ROOT_PASSWORD: MySQLRootPassword
      MYSQL_DATABASE: wordpress
      MYSQL_USER: wp_user
      MYSQL_PASSWORD: wp_password
    volumes:
      - mysql_data:/var/lib/mysql
    networks: [wp_net]
  wordpress:
    depends_on: [db]
    image: wordpress:7.1-apache
    restart: always
    ports:
      - "8888:80"
    environment:
      WORDPRESS_DB_HOST: db
      WORDPRESS_DB_USER: wp_user
      WORDPRESS_DB_PASSWORD: wp_password
      WORDPRESS_DB_NAME: wordpress
    volumes:
      - wp_data:/var/www/html
    networks: [wp_net]
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > fichier` | écrit dans le fichier ce que `cat` reçoit, en le remplaçant |
> | `<<'EOF'` … `EOF` | un *heredoc* : les lignes entre les deux marqueurs sont le texte reçu ; les guillemets autour du premier `EOF` empêchent le shell de toucher aux `$` |

Chaque élément du compose devient une ressource Terraform :

| Dans le compose | Ressource Terraform |
|---|---|
| `image: mysql:8.4` | `docker_image` |
| `networks: wp_net` | `docker_network` |
| `volumes: mysql_data` | `docker_volume` |
| un service (`db`, `wordpress`) | `docker_container` |
| `environment:` | l'argument `env`, une liste de `"NOM=valeur"` |
| `volumes:` d'un service | un bloc imbriqué `volumes { … }` |
| `networks:` d'un service | un bloc imbriqué `networks_advanced { … }` |
| `ports: "8888:80"` | un bloc imbriqué `ports { internal = 80, external = 8888 }` |
| `depends_on: [db]` | rien : une référence au conteneur `db` crée la dépendance |

Les mots de passe sont écrits en clair, comme dans beaucoup de compose d'exemple ; le lab [Paramétrer une configuration Terraform](https://byte-layers.com/fr/labs/terraform-hcl-variables) les sortira du code.

```acknowledge
J'ai lu le compose et la correspondance avec les ressources Terraform
```

## 02.2 - Traduire les images, le réseau, les volumes et db

<!-- goal: configure -->

Le provider se déclare comme à l'étape 01. Copiez le `providers.tf` de la démo dans le dossier de la pile :

```exec
cp ~/byte-layers/terraform/docker-demo/providers.tf ~/byte-layers/terraform/wordpress/
```

🚧 **À écrire** : créez `~/byte-layers/terraform/wordpress/main.tf`. Le squelette donne les images, le réseau et le conteneur `db` presque entier ; complétez les volumes et les deux blocs imbriqués de `db`.

```hcl
# --- Images ---
resource "docker_image" "mysql" {
  name = "mysql:8.4"
}

resource "docker_image" "wordpress" {
  name = "wordpress:7.1-apache"
}

# --- Réseau ---
resource "docker_network" "wp_net" {
  name = "wp_net"
}

# --- Volumes ---
# TODO : une ressource docker_volume "mysql_data", de name "mysql_data"
# TODO : une ressource docker_volume "wp_data", de name "wp_data"

# --- Conteneur db ---
resource "docker_container" "db" {
  name    = "db"
  image   = docker_image.mysql.image_id
  restart = "always"
  env = [
    "MYSQL_ROOT_PASSWORD=MySQLRootPassword",
    "MYSQL_DATABASE=wordpress",
    "MYSQL_USER=wp_user",
    "MYSQL_PASSWORD=wp_password",
  ]

  # TODO : un bloc volumes, volume_name = le name de mysql_data,
  #        container_path = "/var/lib/mysql"
  # TODO : un bloc networks_advanced, name = le name de wp_net
}
```

📖 [docker_volume](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/volume#example-usage) · [docker_container : volumes](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/container#nested-schema-for-volumes) · [docker_container : networks_advanced](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/container#nested-schema-for-networks_advanced)

```hint
Le bloc `volumes` est celui de 01.3, avec `docker_volume.mysql_data.name` et `/var/lib/mysql`. Le bloc `networks_advanced` n'a qu'un argument : `name = docker_network.wp_net.name`.
```

````solution
`main.tf` (jusqu'au conteneur `db`) :

```hcl
# --- Images ---
resource "docker_image" "mysql" {
  name = "mysql:8.4"
}

resource "docker_image" "wordpress" {
  name = "wordpress:7.1-apache"
}

# --- Réseau ---
resource "docker_network" "wp_net" {
  name = "wp_net"
}

# --- Volumes ---
resource "docker_volume" "mysql_data" {
  name = "mysql_data"
}

resource "docker_volume" "wp_data" {
  name = "wp_data"
}

# --- Conteneur db ---
resource "docker_container" "db" {
  name    = "db"
  image   = docker_image.mysql.image_id
  restart = "always"
  env = [
    "MYSQL_ROOT_PASSWORD=MySQLRootPassword",
    "MYSQL_DATABASE=wordpress",
    "MYSQL_USER=wp_user",
    "MYSQL_PASSWORD=wp_password",
  ]

  volumes {
    volume_name    = docker_volume.mysql_data.name
    container_path = "/var/lib/mysql"
  }

  networks_advanced {
    name = docker_network.wp_net.name
  }
}
```
````

`terraform validate` vérifie la syntaxe et les références, sans rien créer ; il a besoin d'un `init` d'abord :

```exec
cd ~/byte-layers/terraform/wordpress && terraform init && terraform validate
```

`Success! The configuration is valid.` : la traduction tient debout.

```verify
D=~/byte-layers/terraform/wordpress
F="$D/main.tf"
[ -f "$F" ] || { echo "Pas de main.tf dans $D."; exit 1; }
grep -Eq 'resource *"docker_volume" *"mysql_data"' "$F" || { echo "Il manque la ressource docker_volume \"mysql_data\"."; exit 1; }
grep -Eq 'resource *"docker_volume" *"wp_data"' "$F" || { echo "Il manque la ressource docker_volume \"wp_data\"."; exit 1; }
grep -Eq 'volume_name *= *docker_volume\.mysql_data\.name' "$F" || { echo "Le conteneur db ne monte pas docker_volume.mysql_data.name."; exit 1; }
grep -Eq 'name *= *docker_network\.wp_net\.name' "$F" || { echo "Le conteneur db n'est pas relié à docker_network.wp_net.name."; exit 1; }
TF=$(command -v terraform || command -v tofu)
(cd "$D" && "$TF" validate >/dev/null 2>&1) || { echo "terraform validate échoue : lancez-le dans $D et lisez l'erreur."; exit 1; }
echo "Les images, le réseau, les volumes et db sont traduits."
```

## 02.3 - Traduire wordpress

<!-- goal: configure -->

Le conteneur `wordpress` suit le même modèle que `db`, avec un bloc de plus : `ports`, qui publie le port 80 du conteneur sur le port 8888 de votre poste. Cette partie est **moins guidée** : la structure est là, à vous d'écrire les arguments à partir du compose et du conteneur `db`.

Un détail mérite une ligne : WordPress doit joindre la base par le nom de son conteneur. Plutôt que d'écrire `db` en dur, faites-y référence dans une **interpolation** : dans une chaîne, `${…}` insère la valeur d'une expression, comme `"tf-${docker_volume.wp_data.name}"` vaudrait `"tf-wp_data"`. La référence crée la dépendance que `depends_on` exprimait dans le compose : Terraform créera `db` avant `wordpress`.

🚧 **À écrire** : ajoutez le conteneur à la fin de `main.tf`.

```hcl
# --- Conteneur wordpress ---
resource "docker_container" "wordpress" {
  name  = "wp"
  image = docker_image.wordpress.image_id
  # TODO : restart, comme db
  # TODO : env, les quatre WORDPRESS_DB_* du compose ;
  #        WORDPRESS_DB_HOST par référence au name de docker_container.db
  # TODO : un bloc ports, internal = 80, external = 8888
  # TODO : un bloc volumes, wp_data dans /var/www/html
  # TODO : un bloc networks_advanced, sur wp_net
}
```

📖 [docker_container : ports](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/container#nested-schema-for-ports) · [docker_container : env](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/container#env-1) · [Terraform : interpolation dans les chaînes](https://developer.hashicorp.com/terraform/language/expressions/strings#interpolation)

```hint
`env` reprend le compose sous forme de liste : `"WORDPRESS_DB_USER=wp_user"`, etc. Le bloc `ports` contient deux lignes : `internal = 80` et `external = 8888`. Les blocs `volumes` et `networks_advanced` sont ceux de `db`, avec `wp_data` et `/var/www/html`.
```

````solution
`main.tf` (le conteneur `wordpress`, à la suite) :

```hcl
# --- Conteneur wordpress ---
resource "docker_container" "wordpress" {
  name    = "wp"
  image   = docker_image.wordpress.image_id
  restart = "always"
  env = [
    "WORDPRESS_DB_HOST=${docker_container.db.name}",
    "WORDPRESS_DB_USER=wp_user",
    "WORDPRESS_DB_PASSWORD=wp_password",
    "WORDPRESS_DB_NAME=wordpress",
  ]

  ports {
    internal = 80
    external = 8888
  }

  volumes {
    volume_name    = docker_volume.wp_data.name
    container_path = "/var/www/html"
  }

  networks_advanced {
    name = docker_network.wp_net.name
  }
}
```
````

```verify
D=~/byte-layers/terraform/wordpress
F="$D/main.tf"
grep -Eq 'resource *"docker_container" *"wordpress"' "$F" 2>/dev/null || { echo "Il manque la ressource docker_container \"wordpress\"."; exit 1; }
grep -Fq 'WORDPRESS_DB_HOST=${docker_container.db.name}' "$F" || { echo "WORDPRESS_DB_HOST doit faire référence à docker_container.db.name."; exit 1; }
grep -Eq 'external *= *8888' "$F" || { echo "Il manque le port externe 8888."; exit 1; }
grep -Eq 'volume_name *= *docker_volume\.wp_data\.name' "$F" || { echo "wordpress ne monte pas docker_volume.wp_data.name."; exit 1; }
[ "$(grep -Ec 'name *= *docker_network\.wp_net\.name' "$F")" -ge 2 ] || { echo "wordpress doit aussi être relié à docker_network.wp_net.name (bloc networks_advanced)."; exit 1; }
TF=$(command -v terraform || command -v tofu)
(cd "$D" && "$TF" validate >/dev/null 2>&1) || { echo "terraform validate échoue : lancez-le dans $D et lisez l'erreur."; exit 1; }
echo "Le conteneur wordpress est traduit."
```

## 02.4 - Monter la pile

<!-- goal: run, observe -->

Appliquez :

```exec
cd ~/byte-layers/terraform/wordpress && terraform apply
```

Le plan annonce `Plan: 7 to add, 0 to change, 0 to destroy.` : deux images, un réseau, deux volumes, deux conteneurs. Répondez `yes`. Le téléchargement des images prend une à deux minutes la première fois ; Terraform affiche `Still creating...` en attendant. Il crée en même temps ce qui ne dépend de rien, puis le reste dans l'ordre :

```text
docker_volume.wp_data: Creating...
docker_volume.mysql_data: Creating...
docker_network.wp_net: Creating...
docker_image.mysql: Creating...
docker_image.wordpress: Creating...
...
docker_container.db: Creating...
docker_container.db: Creation complete after 1s [id=…]
docker_container.wordpress: Creating...
docker_container.wordpress: Creation complete after 2s [id=…]

Apply complete! Resources: 7 added, 0 changed, 0 destroyed.
```

Vérifiez du côté de Docker que les deux conteneurs tournent :

```exec
docker ps --filter name=^db$ --filter name=^wp$
```

Ouvrez [http://localhost:8888](http://localhost:8888) dans votre navigateur : l'assistant d'installation de WordPress s'affiche, avec le choix de la langue. Inutile d'aller plus loin dans l'assistant.

> ⚠️ **Piège : « Error establishing a database connection ».**
> - *Symptôme* : la page affiche cette erreur, ou `curl` répond une erreur 500, dans la première minute.
> - *Cause* : au premier démarrage, MySQL crée sa base dans le volume, ce qui prend environ une minute ; WordPress démarre plus vite et ne trouve pas encore la base.
> - *Correctif* : attendez une minute, puis rechargez la page. Rien à changer dans le code.

Même pile qu'en compose, mais décrite en HCL et suivie par le state : `terraform state list` liste les sept ressources.

```verify
[ "$(docker inspect -f '{{.State.Running}}' db 2>/dev/null)" = "true" ] || { echo "Le conteneur db ne tourne pas : lancez terraform apply dans ~/byte-layers/terraform/wordpress."; exit 1; }
[ "$(docker inspect -f '{{.State.Running}}' wp 2>/dev/null)" = "true" ] || { echo "Le conteneur wp ne tourne pas."; exit 1; }
docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' wp 2>/dev/null | grep -qw wp_net || { echo "Le conteneur wp n'est pas sur le réseau wp_net : il ne trouvera jamais db. Vérifiez son bloc networks_advanced."; exit 1; }
for i in 1 2 3 4 5 6 7 8 9 10; do
  C=$(curl -s --max-time 5 -o /dev/null -w '%{http_code}' -L http://localhost:8888/ 2>/dev/null)
  [ "$C" = 200 ] && break
  sleep 3
done
case "$C" in
  200) echo "WordPress répond sur le port 8888." ;;
  500) echo "WordPress répond 500 : MySQL démarre encore, relancez la vérification dans une minute."; exit 1 ;;
  000) echo "Rien ne répond sur http://localhost:8888 : wp tourne-t-il ? Le port 8888 est-il pris par un autre programme ?"; exit 1 ;;
  *) echo "http://localhost:8888 répond « $C » : relancez la vérification dans une minute."; exit 1 ;;
esac
```
