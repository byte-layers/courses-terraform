---
title: "01 - Préparer le compte AWS"
description: "Choisir la région de Paris, poser une alerte de budget à zéro, créer un utilisateur IAM et sa clé d'accès pour Terraform, puis une paire de clés SSH pour se connecter à la machine."
---

Terraform agit sur AWS **en votre nom** : il lui faut une identité et une clé d'accès. Et pour entrer dans la machine, il vous faudra une clé SSH. Cette étape est un **support** : tout se fait dans la console web d'AWS, une seule fois.

## 01.1 - Une alerte au premier centime

Connectez-vous à la [console AWS](https://console.aws.amazon.com/) avec le compte qui l'a créé, le compte **root**. En haut à droite, le sélecteur de région : choisissez **Europe (Paris)**, dont le code est **`eu-west-3`**. Une région est un ensemble de centres de données ; chaque ressource vit dans une seule, et la console n'affiche que celles de la région choisie.

Avant de créer quoi que ce soit, posez un filet. Dans la barre de recherche, ouvrez **Budgets**, puis **Create budget**, et prenez le modèle **Zero spend budget** : AWS vous écrit dès que vos dépenses dépassent 0,01 $. Indiquez votre adresse mail, puis **Create budget**.

📖 [AWS : Zero spend budget](https://docs.aws.amazon.com/cost-management/latest/userguide/budget-templates.html)

## 01.2 - Un utilisateur pour Terraform

Le compte root peut tout, y compris fermer le compte : on ne lui crée **jamais** de clé d'accès. Terraform aura son propre utilisateur, limité à EC2 et à ses services. Dans la console, ouvrez **IAM** (Identity and Access Management), puis **Users**, **Create user** :

| Écran | Ce que vous saisissez |
|---|---|
| User details | nom `terraform-lab` ; ne cochez pas l'accès à la console |
| Set permissions | **Attach policies directly**, puis cochez la politique **AmazonEC2FullAccess** |
| Review and create | **Create user** |

Ouvrez l'utilisateur créé, onglet **Security credentials**, puis **Create access key**. Choisissez le cas **Command Line Interface (CLI)**, cochez la confirmation, puis **Create access key**. AWS affiche deux valeurs : l'**access key ID**, qui commence par `AKIA`, et la **secret access key**, montrée une seule fois. Gardez la page ouverte.

Le provider AWS de Terraform cherche ces clés, entre autres, dans le fichier `~/.aws/credentials`, celui qu'utilise aussi la CLI `aws`. Créez le dossier :

```exec
mkdir -p ~/.aws
```

🚧 **À écrire** : créez `~/.aws/credentials` dans votre éditeur, et collez-y vos deux valeurs à la place des `…`. Si le fichier existe déjà avec un profil `[default]`, gardez-le et sautez ce geste.

```ini
[default]
aws_access_key_id     = AKIA…
aws_secret_access_key = …
```

Ce fichier contient un secret : il ne va dans aucun dépôt Git, et il reste dans votre dossier personnel, hors du dossier du lab. C'est aussi pourquoi vous l'écrivez dans l'éditeur, et non par une commande : un secret tapé dans le terminal reste dans l'historique du shell.

> ⚖️ **Remarque.** Une clé d'accès sans date de fin et la politique **AmazonEC2FullAccess** sont des raccourcis de lab. En équipe, on se connecte par **IAM Identity Center** (`aws sso login`), avec des clés temporaires, et chaque rôle n'a que les droits dont il a besoin.

📖 [AWS : le fichier credentials](https://docs.aws.amazon.com/sdkref/latest/guide/file-format.html#file-format-creds) · [Provider AWS : Shared Configuration and Credentials Files](https://registry.terraform.io/providers/hashicorp/aws/latest/docs#shared-configuration-and-credentials-files)

## 01.3 - Une paire de clés SSH

Une machine EC2 n'a pas de mot de passe : on y entre avec une **paire de clés**. AWS garde la clé **publique** et l'installe sur la machine ; vous gardez la clé **privée**, un fichier `.pem`. Toujours dans la région de Paris, ouvrez **EC2**, puis **Key Pairs** dans le menu de gauche, et **Create key pair** :

| Champ | Valeur |
|---|---|
| Name | `byte-layers-lab` (Terraform la désignera par ce nom) |
| Key pair type | **ED25519** |
| Private key file format | **.pem** |

**Create key pair** télécharge `byte-layers-lab.pem`. AWS n'en garde aucune copie : perdue, elle ne se récupère pas. Rangez-la dans `~/.ssh` :

```exec
mkdir -p ~/.ssh && mv ~/Downloads/byte-layers-lab.pem ~/.ssh/
```

Si votre navigateur télécharge ailleurs que dans `~/Downloads`, adaptez le chemin. `ssh` refuse une clé privée que d'autres utilisateurs du poste peuvent lire ; `chmod 400` la rend lisible par vous seul :

```exec
chmod 400 ~/.ssh/byte-layers-lab.pem
```

📖 [EC2 : créer une paire de clés](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/create-key-pairs.html)

```verify
[ -f ~/.aws/credentials ] || { echo "Pas de fichier ~/.aws/credentials."; exit 1; }
grep -q '^\[default\]' ~/.aws/credentials || { echo "~/.aws/credentials : il manque la ligne [default]."; exit 1; }
grep -Eq '^ *aws_access_key_id *= *"?[A-Z0-9]{16,}' ~/.aws/credentials || { echo "~/.aws/credentials : il manque aws_access_key_id = AKIA…"; exit 1; }
grep -Eq '^ *aws_secret_access_key *= *[^ ]+' ~/.aws/credentials || { echo "~/.aws/credentials : il manque aws_secret_access_key = …"; exit 1; }
[ -f ~/.ssh/byte-layers-lab.pem ] || { echo "Pas de ~/.ssh/byte-layers-lab.pem : avez-vous déplacé la clé téléchargée ?"; exit 1; }
echo "Les clés d'accès et la clé SSH sont en place."
```
