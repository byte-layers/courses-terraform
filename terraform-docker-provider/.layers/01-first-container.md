---
title: "01 - Un conteneur, puis un volume"
description: "Déclarer le provider kreuzwerker/docker, créer une image et un conteneur reliés par une référence, modifier un réglage sur place, monter un volume et lire le remplacement que cela impose."
---

Avant la vraie pile, une démo courte : une image, un conteneur, puis un volume. La structure de chaque bloc est donnée, vous en complétez deux ; le but est d'observer comment Terraform les relie et ce que chaque changement lui coûte. 01.1 est un **objectif**, 01.2 et 01.3 sont des **expériences**, 01.4 est un **support**.

## 01.1 - Un conteneur qui tourne

<!-- goal: configure, run -->

Créez le dossier de la démo :

```exec
mkdir -p ~/byte-layers/terraform/docker-demo && cd ~/byte-layers/terraform/docker-demo
```

Le provider Docker n'est pas édité par HashiCorp : il est maintenu par la société kreuzwerker, d'où sa source `kreuzwerker/docker`. Sa version s'écrit cette fois avec une **contrainte** : `~> 4.7` accepte 4.7, 4.8 et les suivantes, mais pas 5.0. On reçoit ainsi les corrections sans risquer une version majeure qui casserait la configuration ; le lock file fixe ensuite la version exacte installée.

🚧 **À écrire** : créez `~/byte-layers/terraform/docker-demo/providers.tf`, sur le modèle de celui du lab précédent.

```hcl
terraform {
  required_providers {
    docker = {
      # TODO : source, le provider docker de kreuzwerker
      # TODO : version, la contrainte ~> 4.7
    }
  }
}

provider "docker" {}             # rien à régler : il trouve Docker seul
```

📖 [Terraform : Version constraints](https://developer.hashicorp.com/terraform/language/expressions/version-constraints#operators) · [Provider kreuzwerker/docker](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs#example-usage)

```hint
`source  = "kreuzwerker/docker"` et `version = "~> 4.7"`, dans le bloc `docker = { … }`.
```

````solution
`providers.tf` :

```hcl
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.7"
    }
  }
}

provider "docker" {}
```
````

Le bloc `provider "docker" {}` règle le provider ; vide, il se connecte au Docker de votre poste par son adresse habituelle.

Dans `main.tf`, deux ressources. `docker_image` télécharge une image ; `docker_container` crée un conteneur à partir de cette image. Le conteneur doit savoir quelle image utiliser : au lieu de recopier son nom, on écrit une **référence** à l'autre ressource, `docker_image.ubuntu.image_id`, soit `<type>.<nom>.<attribut>`. L'attribut `image_id` est l'identifiant de l'image, connu une fois téléchargée.

🚧 **À écrire** : créez `~/byte-layers/terraform/docker-demo/main.tf` à partir de ce squelette.

```hcl
resource "docker_image" "ubuntu" {
  name = "ubuntu:24.04"          # une version précise, jamais :latest
}

resource "docker_container" "demo" {
  name    = "tf-demo"
  # TODO : image, une référence à l'attribut image_id de docker_image.ubuntu
  command = ["sleep", "infinity"] # garde le conteneur en vie
}
```

📖 [docker_container : image](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/container#image-1) · [Terraform : références aux ressources](https://developer.hashicorp.com/terraform/language/expressions/references#resources)

```hint
`image   = docker_image.ubuntu.image_id`, sans guillemets : c'est une référence, pas un texte.
```

````solution
`main.tf` :

```hcl
resource "docker_image" "ubuntu" {
  name = "ubuntu:24.04"
}

resource "docker_container" "demo" {
  name    = "tf-demo"
  image   = docker_image.ubuntu.image_id
  command = ["sleep", "infinity"]
}
```
````

Initialisez le dossier, ce qui télécharge le provider Docker, puis appliquez :

```exec
terraform init && terraform apply
```

`&&` enchaîne la seconde commande seulement si la première réussit. Le plan annonce `Plan: 2 to add`. Répondez `yes` :

```text
docker_image.ubuntu: Creating...
docker_image.ubuntu: Creation complete after 4s [id=sha256:…ubuntu:24.04]
docker_container.demo: Creating...
docker_container.demo: Creation complete after 1s [id=…]

Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
```

L'image est créée **avant** le conteneur. Vous n'avez écrit aucun ordre : la référence `docker_image.ubuntu.image_id` dit que le conteneur a besoin de l'image, et Terraform en déduit l'ordre. C'est une **dépendance implicite**. Docker le confirme :

```exec
docker ps --filter name=tf-demo
```

Le conteneur `tf-demo` est `Up`.

> ⚠️ **Piège : Terraform ne trouve pas Docker.**
> - *Symptôme* : `Error: Error pinging Docker server` ou `Cannot connect to the Docker daemon at unix:///var/run/docker.sock`.
> - *Cause* : Docker ne tourne pas, ou, sous macOS, Docker Desktop n'expose pas son adresse habituelle (réglage *Settings > Advanced > Allow the default Docker socket to be used*).
> - *Correctif* : démarrez Docker Desktop et cochez ce réglage ; ou donnez l'adresse au provider : `provider "docker" { host = "unix://${pathexpand("~/.docker/run/docker.sock")}" }`. Sous Linux, votre utilisateur doit être dans le groupe `docker`.

```verify
D=~/byte-layers/terraform/docker-demo
grep -Eq 'source *= *"kreuzwerker/docker"' "$D/providers.tf" 2>/dev/null || { echo "providers.tf : il manque source = \"kreuzwerker/docker\"."; exit 1; }
grep -Eq 'image *= *docker_image\.ubuntu\.image_id' "$D/main.tf" 2>/dev/null || { echo "main.tf : le conteneur doit référencer docker_image.ubuntu.image_id."; exit 1; }
[ "$(docker inspect -f '{{.State.Running}}' tf-demo 2>/dev/null)" = "true" ] || { echo "Le conteneur tf-demo ne tourne pas : lancez terraform apply et répondez yes."; exit 1; }
echo "tf-demo tourne, créé par Terraform."
```

## 01.2 - Modifier un réglage sur place

<!-- goal: configure, observe -->

🧪 **Expérience.** Ajoutez une ligne au conteneur, sous `command` : `restart = "unless-stopped"`, la **politique de redémarrage** de Docker (relancer le conteneur après un arrêt, sauf arrêt demandé). Demandez le plan :

```exec
cd ~/byte-layers/terraform/docker-demo && terraform plan
```

Le plan modifie le conteneur sans le recréer :

```text
  # docker_container.demo will be updated in-place
  ~ resource "docker_container" "demo" {
      ~ restart                                     = "no" -> "unless-stopped"
        ...
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

`update in-place` et « 1 to change » : Docker sait changer la politique de redémarrage d'un conteneur qui tourne, le provider le fait donc sur place. Appliquez :

```exec
terraform apply
```

Répondez `yes` : `Resources: 0 added, 1 changed, 0 destroyed.`

```verify
[ "$(docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' tf-demo 2>/dev/null)" = "unless-stopped" ] || { echo "tf-demo n'a pas la politique unless-stopped : ajoutez restart = \"unless-stopped\" puis terraform apply."; exit 1; }
echo "La politique de redémarrage a changé sur place."
```

## 01.3 - Monter un volume : un remplacement

<!-- goal: configure, observe -->

🧪 **Expérience.** Un conteneur ne garde rien : ce qu'il écrit disparaît avec lui. On lui ajoute un **volume** Docker. Dans `main.tf`, ajoutez la ressource du volume, entre l'image et le conteneur :

```hcl
resource "docker_volume" "demo_data" {
  name = "tf-demo-data"
}
```

Puis, à la fin du bloc du conteneur, avant son `}`, un **bloc imbriqué** `volumes`, qui le monte dans `/data` :

```hcl
  volumes {
    volume_name    = docker_volume.demo_data.name
    container_path = "/data"
  }
```

Un bloc imbriqué n'a pas de `=` : il se répète autant de fois qu'il y a de volumes à monter. Demandez le plan :

```exec
cd ~/byte-layers/terraform/docker-demo && terraform plan
```

Le plan est long ; trois lignes comptent :

```text
  # docker_container.demo must be replaced
-/+ resource "docker_container" "demo" {
      + volumes { # forces replacement
...
Plan: 2 to add, 0 to change, 1 to destroy.
```

« 2 to add » : le volume, et le nouveau conteneur. « 1 to destroy » : l'ancien conteneur. Docker ne sait pas monter un volume dans un conteneur existant ; le provider le recrée donc, comme l'écrit `# forces replacement`. Appliquez :

```exec
terraform apply
```

Répondez `yes`. Écrivez maintenant dans le volume, depuis le conteneur :

```exec
docker exec tf-demo sh -c 'echo coucou > /data/test && cat /data/test'
```

`docker exec` lance une commande dans le conteneur ; `sh -c '…'` lui fait interpréter la ligne entière, redirection `>` comprise. Il répond `coucou`.

> ⚖️ Ici, recréer le conteneur ne coûte rien. Sur une vraie infrastructure, un remplacement peut couper un service ou perdre des données : c'est la ligne du plan à lire avant tout `yes`.

```verify
docker volume inspect tf-demo-data >/dev/null 2>&1 || { echo "Le volume tf-demo-data n'existe pas : ajoutez la ressource docker_volume puis terraform apply."; exit 1; }
docker exec tf-demo cat /data/test 2>/dev/null | grep -q coucou || { echo "Le conteneur n'a pas /data/test : le volume est-il monté, et la commande docker exec lancée ?"; exit 1; }
echo "Le volume est monté dans /data."
```

## 01.4 - Ce que valent ces briques sur une vraie infrastructure

Image, conteneur, volume, réseau : chacune a son équivalent chez un fournisseur de cloud, avec la même logique de références entre ressources.

| Docker | Chez un fournisseur de cloud (exemple AWS) |
|---|---|
| `docker_network` | un réseau virtuel, un sous-réseau (`aws_vpc`, `aws_subnet`) |
| `docker_volume` | un disque (`aws_ebs_volume`) |
| `docker_container` | une machine virtuelle (`aws_instance`) |
| `docker_image` | une image de machine (`aws_ami`) |

Cette étape est un **support** : la démo a servi, détruisez-la.

```exec
terraform destroy
```

Répondez `yes` : `Destroy complete! Resources: 3 destroyed.` Le provider supprime aussi l'image téléchargée, puisqu'elle est une ressource gérée.

📖 [docker_volume](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/volume) · [docker_container : volumes](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/container#nested-schema-for-volumes)

```verify
! docker inspect tf-demo >/dev/null 2>&1 || { echo "tf-demo existe encore : lancez terraform destroy dans ~/byte-layers/terraform/docker-demo."; exit 1; }
! docker volume inspect tf-demo-data >/dev/null 2>&1 || { echo "Le volume tf-demo-data existe encore : terraform destroy est-il allé au bout ?"; exit 1; }
echo "La démo est détruite."
```
