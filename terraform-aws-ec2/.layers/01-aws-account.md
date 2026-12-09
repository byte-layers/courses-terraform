---
title: "01 - Préparer votre accès AWS"
description: "Avec un compte de formation ou votre propre compte : entrer dans la console en région de Paris, ranger les clés d'accès de Terraform dans ~/.aws/credentials, puis la clé privée SSH dans ~/.ssh."
---

## 01.1 - Entrer dans un compte de formation

> ℹ️ **Deux pistes.** Votre formateur vous a remis un compte de formation : suivez cette section, puis passez à 01.3. Vous utilisez votre propre compte AWS : passez directement à 01.2.

Dans tout le lab, **votre nom** désigne votre identifiant, en minuscules, sans espace : sur un compte de formation, votre nom d'utilisateur AWS ; sur votre compte, un nom court de votre choix, `alice` par exemple. Plusieurs apprenants partagent parfois le même compte : chaque chose que vous créez portera ce nom.

> ⚠️ **Avant de continuer : récupérez vos accès.** Un compte de formation ne s'utilise qu'avec les quatre accès ci-dessous, que votre formateur vous remet. S'il vous en manque un, demandez-le avant d'aller plus loin : sans clé d'accès, Terraform ne peut rien faire, et sans clé SSH, vous n'entrerez pas dans la machine.

Les accès d'un compte de formation :

| Élément | Exemple | À quoi il sert |
|---|---|---|
| l'adresse de connexion du compte | `https://123456789012.signin.aws.amazon.com/console` | entrer dans la console |
| votre nom d'utilisateur et un mot de passe provisoire | `alice` | la console vous fera changer le mot de passe |
| une **clé d'accès** : un identifiant qui commence par `AKIA` et une clé secrète | `AKIA…` | Terraform, en 01.3 |
| votre clé privée SSH, `<votre nom>.pem` | `alice.pem` | entrer dans la machine, en 01.4 |

Ouvrez l'adresse de connexion, entrez votre nom et le mot de passe provisoire, puis choisissez votre mot de passe. En haut à droite, le sélecteur de région : choisissez **Europe (Paris)**, dont le code est **`eu-west-3`**.

![Le sélecteur de région de la console AWS, ouvert, Paris (eu-west-3) en surbrillance](assets/ec2-01-region.png)

> ℹ️ **Rappel : la région.** Une région est un ensemble de centres de données ; chaque ressource vit dans une seule, et la console n'affiche que celles de la région choisie. Une machine « disparue » est souvent une machine créée dans une autre région.

Le compte est partagé par le groupe : vous y verrez peut-être les machines des autres. Ne touchez qu'aux vôtres, celles qui portent votre nom. Passez à 01.3.

## 01.2 - Préparer votre propre compte AWS

> ⚠️ **Attention : avez-vous un compte de formation ?** 01.1 vous a proposé d'utiliser un compte de formation. Si c'est votre cas, cette section ne vous concerne pas : passez à 01.3. Sinon, vous préparez ici votre propre compte, et tout ce que vous y créez est facturé à votre carte au-delà de l'offre gratuite : posez l'alerte ci-dessous avant toute chose, et allez jusqu'à l'étape 06, qui détruit tout.

Dans tout le lab, **votre nom** est un nom court de votre choix, en minuscules, sans espace : `alice` par exemple. Chaque chose que vous créez le portera.

Connectez-vous à la [console AWS](https://console.aws.amazon.com/) avec l'adresse mail et le mot de passe choisis à l'inscription, le compte **root**, qui peut tout faire, et choisissez la région **Europe (Paris)**, `eu-west-3`, dans le sélecteur en haut à droite.

**Une alerte au premier centime.** Dans la barre de recherche, ouvrez **Budgets**, puis **Create budget**, et prenez le modèle **Zero spend budget** : AWS vous écrit dès que vos dépenses dépassent 0,01 $, avec quelques heures de retard, car il ne compte pas les dépenses en temps réel. Indiquez votre adresse mail, puis **Create budget**.

📖 [AWS : Zero spend budget](https://docs.aws.amazon.com/cost-management/latest/userguide/budget-templates.html)

**Un utilisateur pour Terraform.** Le compte root peut tout, y compris fermer le compte : on ne lui crée **jamais** de clé d'accès. Terraform aura son propre utilisateur. Ouvrez **IAM** (Identity and Access Management), puis **Users**, **Create user** :

| Écran | Ce que vous saisissez |
|---|---|
| User details | votre nom ; ne cochez pas l'accès à la console |
| Set permissions | **Attach policies directly**, puis cochez la politique **AmazonEC2FullAccess** |
| Review and create | **Create user** |

Ouvrez l'utilisateur créé, onglet **Security credentials**, puis **Create access key**. Choisissez le cas **Command Line Interface (CLI)**, cochez la confirmation, **Next**, puis **Create access key**. AWS affiche l'**access key ID**, qui commence par `AKIA`, et la **secret access key**, montrée une seule fois. Gardez la page ouverte pour 01.3.

![La page Retrieve access keys d'IAM : l'identifiant de la clé, et la clé secrète masquée derrière Show](assets/ec2-01-access-keys.png)

> ⚖️ **Des raccourcis de lab.** Une clé d'accès sans date de fin et la politique **AmazonEC2FullAccess** sont des raccourcis de lab. En équipe, on se connecte par **IAM Identity Center** (`aws sso login`), avec des clés temporaires, et chaque rôle n'a que les droits dont il a besoin.

## 01.3 - Ranger la clé d'accès pour Terraform

Le provider AWS de Terraform cherche la clé d'accès, entre autres, dans le fichier `~/.aws/credentials`, celui qu'utilise aussi la CLI `aws`. Créez le dossier :

```exec
mkdir -p ~/.aws
```

🚧 **À compléter** : créez `~/.aws/credentials` dans votre éditeur avec ces trois lignes, et remplacez les `____`. Si le fichier existe déjà avec un profil `[default]`, gardez-le et sautez ce geste.

```ini
[default]
aws_access_key_id     = ____ ; l'identifiant qui commence par AKIA
aws_secret_access_key = ____ ; la clé secrète, montrée une seule fois
```

Effacez aussi les commentaires après le `;` : il reste trois lignes, `[default]` et vos deux valeurs.

Ce fichier contient un secret : il ne va dans aucun dépôt Git, et il reste dans votre dossier personnel, hors du dossier du lab. C'est aussi pourquoi vous l'écrivez dans l'éditeur, et non par une commande : un secret tapé dans le terminal reste dans l'historique du shell.

📖 [AWS : le fichier credentials](https://docs.aws.amazon.com/sdkref/latest/guide/file-format.html#file-format-creds) · [Provider AWS : Shared Configuration and Credentials Files](https://registry.terraform.io/providers/hashicorp/aws/latest/docs#shared-configuration-and-credentials-files)

```hint
Le fichier terminé ressemble à ceci, avec vos deux valeurs à vous (celles-ci sont les exemples de la documentation d'AWS) :

    [default]
    aws_access_key_id     = AKIAIOSFODNN7EXAMPLE
    aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```

```verify
[ -f ~/.aws/credentials ] || { echo "Pas de fichier ~/.aws/credentials."; exit 1; }
grep -q '____' ~/.aws/credentials && { echo "~/.aws/credentials : il reste une valeur ____ à remplacer."; exit 1; }
grep -q '^\[default\]' ~/.aws/credentials || { echo "~/.aws/credentials : il manque la ligne [default]."; exit 1; }
grep -Eq '^ *aws_access_key_id *= *"?[A-Z0-9]{16,}"? *$' ~/.aws/credentials || { echo "~/.aws/credentials : aws_access_key_id = AKIA… attendu, seul sur sa ligne (sans commentaire)."; exit 1; }
grep -Eq '^ *aws_secret_access_key *= *[^ ;]+ *$' ~/.aws/credentials || { echo "~/.aws/credentials : aws_secret_access_key = … attendu, seul sur sa ligne (sans commentaire)."; exit 1; }
echo "La clé d'accès est en place."
```

## 01.4 - Ranger la clé privée SSH

Une machine EC2 n'a pas de mot de passe : on y entre avec une **paire de clés**. AWS garde la clé **publique**, sous un nom, et l'installe sur la machine ; vous gardez la clé **privée**, un fichier `.pem`. Dans tout le lab, la paire porte **votre nom**.

**Compte de formation** : la paire existe déjà, à votre nom, et votre formateur vous a remis sa clé privée, `<votre nom>.pem`.

**Votre compte** : créez-la. Toujours dans la région de Paris, ouvrez **EC2**, puis **Key Pairs** dans le menu de gauche, et **Create key pair** :

| Champ | Valeur |
|---|---|
| Name | votre nom |
| Key pair type | **ED25519** |
| Private key file format | **.pem** |

**Create key pair** télécharge `<votre nom>.pem`. AWS n'en garde aucune copie : perdue, elle ne se récupère pas.

![La page Key pairs d'EC2, filtrée sur le nom : la paire à votre nom ; celle-ci, créée par un formateur, est de type rsa ; si vous la créez vous-même, elle sera de type ED25519](assets/ec2-01-key-pairs.png)

Dans les deux cas, rangez le fichier dans `~/.ssh`, en remplaçant `alice` par votre nom, et `~/Downloads` par le dossier où se trouve le fichier :

```exec
mkdir -p ~/.ssh && mv ~/Downloads/alice.pem ~/.ssh/
```

`ssh` refuse une clé privée que d'autres utilisateurs du poste peuvent lire ; `chmod 400` la rend lisible par vous seul :

```exec
chmod 400 ~/.ssh/alice.pem
```

📖 [EC2 : créer une paire de clés](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/create-key-pairs.html)

```verify
ls ~/.ssh/*.pem >/dev/null 2>&1 || { echo "Pas de fichier .pem dans ~/.ssh : avez-vous déplacé la clé privée ?"; exit 1; }
for k in ~/.ssh/*.pem; do
  case "$(ls -l "$k" | cut -c1-10)" in -r--------|-rw-------) echo "La clé $k est en place, lisible par vous seul."; exit 0 ;; esac
done
echo "Les .pem de ~/.ssh sont lisibles par d'autres : lancez chmod 400 sur le vôtre."; exit 1
```
