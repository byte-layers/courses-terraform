---
title: "02 - Écrire une ressource, puis init, plan, apply"
description: "Écrire le bloc terraform qui déclare le provider local, puis une ressource local_file ; lancer terraform init, lire le plan, appliquer et voir le fichier créé."
---

Une configuration Terraform est un dossier de fichiers `.tf`, écrits en **HCL** (HashiCorp Configuration Language). Vous en écrivez deux : l'un dit quel **provider** utiliser, l'autre décrit la **ressource** voulue. Puis vous déroulez le cycle de Terraform : `init`, `plan`, `apply`. Les deux sections sont des **objectifs**.

## 02.1 - Déclarer le provider et la ressource

<!-- goal: configure -->

Terraform ne sait rien faire seul. Chaque plateforme qu'il pilote, un cloud, Docker, votre disque, est gérée par un **provider** : un plugin, téléchargé depuis le registre de Terraform, qui sait créer, lire, modifier et supprimer les ressources de cette plateforme. Le provider `hashicorp/local` gère des fichiers sur la machine qui lance Terraform.

Créez le dossier du lab et placez-vous dedans :

```exec
mkdir -p ~/byte-layers/terraform/first && cd ~/byte-layers/terraform/first
```

`mkdir -p` crée le dossier et ses parents manquants, sans erreur s'il existe déjà.

Le premier fichier, `providers.tf`, contient un bloc `terraform` : les réglages de Terraform lui-même. Son bloc `required_providers` liste les providers dont la configuration a besoin, chacun avec deux arguments :

| Argument | Rôle |
|---|---|
| `source` | où trouver le provider dans le registre : `<éditeur>/<nom>` ; celui des fichiers locaux est publié par HashiCorp sous le nom `local` |
| `version` | quelle version accepter ; un numéro seul l'**épingle**. Prenez la dernière version listée sur la page du provider, `2.9.1` au moment d'écrire ce lab |

Épingler la version garantit que vous, un collègue et un pipeline utilisez exactement le même provider.

🚧 **À écrire** : créez `~/byte-layers/terraform/first/providers.tf` dans votre éditeur, à partir de ce squelette.

```hcl
terraform {
  required_providers {
    local = {                    # le nom court du provider dans la configuration
      # TODO : source, l'adresse du provider dans le registre
      # TODO : version, le numéro épinglé, entre guillemets
    }
  }
}
```

📖 [Terraform : Require providers](https://developer.hashicorp.com/terraform/language/providers/requirements#require-providers) · [Source addresses](https://developer.hashicorp.com/terraform/language/providers/requirements#source-addresses)

```hint
Deux lignes dans le bloc `local = { … }` : `source  = "hashicorp/local"` et `version = "2.9.1"`. Les valeurs sont des chaînes, entre guillemets.
```

````solution
`providers.tf` :

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "2.9.1"
    }
  }
}
```
````

Le second fichier, `main.tf`, décrit la ressource. Tout en HCL est une suite de **blocs** ; une ressource s'écrit ainsi :

```hcl
resource "local_file" "sample" {
  content = "…"
}
```

| Élément | Ici | Rôle |
|---|---|---|
| type de bloc | `resource` | on déclare une ressource à gérer |
| type de ressource | `local_file` | quoi créer ; le préfixe `local_` dit quel provider s'en charge |
| nom local | `sample` | un nom libre, pour désigner la ressource ailleurs dans la configuration : `local_file.sample` |
| arguments | `content`, `filename` | les réglages de la ressource, `nom = valeur` |

Pour `local_file`, deux arguments suffisent : `content`, le texte du fichier, et `filename`, son chemin. Pour le chemin, Terraform fournit `path.module`, le dossier qui contient vos fichiers `.tf` : le fichier sera créé à côté d'eux. On l'insère dans une chaîne avec `${…}`, une **interpolation**.

🚧 **À écrire** : créez `~/byte-layers/terraform/first/main.tf` à partir de ce squelette.

```hcl
resource "local_file" "sample" {
  # TODO : content, le texte "Bonjour Terraform !" (le verify le cherche)
  # TODO : filename, sample.txt dans le dossier ${path.module}
}
```

📖 [Provider local : local_file, Argument Reference](https://registry.terraform.io/providers/hashicorp/local/latest/docs/resources/file#argument-reference) · [Terraform : path.module](https://developer.hashicorp.com/terraform/language/expressions/references#path-module) · [Le bloc resource](https://developer.hashicorp.com/terraform/language/block/resource#resource)

```hint
`content  = "Bonjour Terraform !"` puis `filename = "${path.module}/sample.txt"`. Le `${path.module}` se place dans la chaîne, entre les guillemets.
```

````solution
`main.tf` :

```hcl
resource "local_file" "sample" {
  content  = "Bonjour Terraform !"
  filename = "${path.module}/sample.txt"
}
```
````

Terraform lit **tous** les fichiers `.tf` du dossier, dans n'importe quel ordre : les répartir en `providers.tf` et `main.tf` n'est qu'une convention, pour s'y retrouver. Vous trouverez souvent aussi `variables.tf` et `outputs.tf`.

```verify
D=~/byte-layers/terraform/first
[ -f "$D/providers.tf" ] || { echo "Pas de providers.tf dans $D."; exit 1; }
[ -f "$D/main.tf" ] || { echo "Pas de main.tf dans $D."; exit 1; }
grep -Eq 'source *= *"hashicorp/local"' "$D/providers.tf" || { echo "providers.tf : il manque source = \"hashicorp/local\"."; exit 1; }
grep -Eq 'version *= *"' "$D/providers.tf" || { echo "providers.tf : il manque la version du provider."; exit 1; }
grep -Eq 'resource *"local_file" *"sample"' "$D/main.tf" || { echo "main.tf : il manque le bloc resource \"local_file\" \"sample\"."; exit 1; }
grep -Eq 'content *= *"' "$D/main.tf" || { echo "main.tf : il manque l'argument content."; exit 1; }
grep -Eq 'filename *= *"\$\{ *path\.module *\}/sample\.txt"' "$D/main.tf" || { echo "main.tf : filename doit valoir \"\${path.module}/sample.txt\"."; exit 1; }
echo "Les deux fichiers sont écrits."
```

## 02.2 - Initialiser, planifier, appliquer

<!-- goal: run, observe -->

Trois commandes, toujours dans cet ordre la première fois.

`terraform init` prépare le dossier : il lit `required_providers` et télécharge le provider.

```exec
cd ~/byte-layers/terraform/first && terraform init
```

Terraform raconte ce qu'il fait, puis conclut :

```text
Initializing provider plugins...
- Finding hashicorp/local versions matching "2.9.1"...
- Installing hashicorp/local v2.9.1...
- Installed hashicorp/local v2.9.1 (signed by HashiCorp)
Terraform has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
...
Terraform has been successfully initialized!
```

Deux choses sont apparues dans le dossier. `.terraform/` contient le provider téléchargé : c'est un cache, qu'on ne versionne pas. `.terraform.lock.hcl`, le **lock file**, note la version exacte choisie et ses empreintes : on le **versionne** avec le code, pour que chacun installe le même provider, comme le conseille le message.

`terraform plan` compare ce que vous décrivez à ce qui existe, et affiche ce qu'il **ferait**, sans rien changer :

```exec
terraform plan
```

Le plan annonce une création, la seule ressource du fichier :

```text
Terraform will perform the following actions:

  # local_file.sample will be created
  + resource "local_file" "sample" {
      + content              = "Bonjour Terraform !"
      + content_md5          = (known after apply)
      + filename             = "./sample.txt"
      + id                   = (known after apply)
      ...
    }

Plan: 1 to add, 0 to change, 0 to destroy.
```

Le `+` veut dire « sera créé ». `(known after apply)` marque les valeurs que Terraform ne connaîtra qu'après la création, comme l'empreinte du fichier. Le plan ne touche à rien : le dossier ne contient toujours pas de `sample.txt`.

`terraform apply` refait le plan, vous le montre, puis demande confirmation :

```exec
terraform apply
```

Terraform attend que vous tapiez `yes` (le mot entier) puis Entrée ; toute autre réponse annule. Il conclut par :

```text
local_file.sample: Creating...
local_file.sample: Creation complete after 0s [id=…]

Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

Le fichier existe maintenant ; affichez-le :

```exec
cat sample.txt
```

`Bonjour Terraform !` s'affiche. Vous n'avez écrit aucune commande de création : vous avez décrit le fichier voulu, et Terraform a trouvé quoi faire.

📖 [terraform init](https://developer.hashicorp.com/terraform/cli/commands/init) · [terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [terraform apply](https://developer.hashicorp.com/terraform/cli/commands/apply) · [Le lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock)

```verify
D=~/byte-layers/terraform/first
[ -d "$D/.terraform" ] || { echo "Pas de dossier .terraform : lancez terraform init dans $D."; exit 1; }
[ -f "$D/.terraform.lock.hcl" ] || { echo "Pas de .terraform.lock.hcl : terraform init a-t-il réussi ?"; exit 1; }
[ -f "$D/sample.txt" ] || { echo "Pas de sample.txt : lancez terraform apply et répondez yes."; exit 1; }
grep -q "Bonjour Terraform" "$D/sample.txt" || { echo "sample.txt ne contient pas « Bonjour Terraform ! »."; exit 1; }
[ -f "$D/terraform.tfstate" ] || { echo "Pas de terraform.tfstate : l'apply est-il allé au bout ?"; exit 1; }
echo "Terraform a créé sample.txt."
```
