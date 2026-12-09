---
title: "02 - Déclarer le provider AWS"
description: "Compléter le bloc required_providers du provider hashicorp/aws et le bloc provider qui fixe la région eu-west-3, puis lancer terraform init."
---

## 02.1 - Déclarer le provider et sa région

> ℹ️ Comme les fichiers locaux du lab [Créer sa première ressource Terraform](https://byte-layers.com/fr/labs/terraform-first-config), AWS se pilote par un **provider** : `hashicorp/aws`, qui traduit chaque ressource en appels à l'API d'AWS. Cette étape est un **objectif**.

<!-- goal: configure, run -->

Créez le dossier du lab et placez-vous dedans :

```exec
mkdir -p ~/byte-layers/terraform/aws-ec2 && cd ~/byte-layers/terraform/aws-ec2
```

> ℹ️ **Rappel : le provider.** Terraform ne sait rien d'AWS. Le bloc `terraform { required_providers { … } }` dit quel plugin télécharger (sa `source`) et quelle version épingler ; `terraform init` le télécharge. Le bloc `provider "aws"`, nouveau ici, règle ce plugin : pour AWS, la **région**.

Les clés d'accès n'y figurent pas : le provider les lit automatiquement dans `~/.aws/credentials`.

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-ec2/providers.tf` avec ce contenu, et remplacez chaque `____`.

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "____" # la dernière version, sur la page du provider dans le registre
    }
  }
}

provider "aws" {
  region = "____" # le code de la région de Paris (01.1)
}
```

📖 [Le provider AWS dans le registre](https://registry.terraform.io/providers/hashicorp/aws/latest) · [Les régions AWS](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)

```hint
La version s'affiche en haut de la page du registre, à côté du nom du provider : `6.75.0` au moment d'écrire ce lab. La région de Paris : `eu-west-3`.
```

````solution
`providers.tf` :

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.75.0"
    }
  }
}

provider "aws" {
  region = "eu-west-3"
}
```
````

Téléchargez le provider, comme au premier lab :

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform init
```

Le provider AWS est gros, plus de 100 Mo : le téléchargement prend un moment. Terraform conclut :

```text
- Installing hashicorp/aws v6.75.0...
- Installed hashicorp/aws v6.75.0 (signed by HashiCorp)
...
Terraform has been successfully initialized!
```

`init` ne contacte pas AWS : vos clés ne servent qu'au premier `plan`.

```verify
D=~/byte-layers/terraform/aws-ec2
[ -f "$D/providers.tf" ] || { echo "Pas de providers.tf dans $D."; exit 1; }
grep -q '____' "$D/providers.tf" && { echo "providers.tf : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq 'source *= *"hashicorp/aws"' "$D/providers.tf" || { echo "providers.tf : il manque source = \"hashicorp/aws\"."; exit 1; }
grep -Eq 'version *= *"[~>=< ]*[0-9]+\.[0-9]+' "$D/providers.tf" || { echo "providers.tf : version doit être un numéro, 6.75.0 par exemple."; exit 1; }
grep -Eq 'region *= *"eu-west-3"' "$D/providers.tf" || { echo "providers.tf : region doit valoir \"eu-west-3\", la région de Paris."; exit 1; }
[ -d "$D/.terraform" ] || { echo "Pas de dossier .terraform : lancez terraform init dans $D."; exit 1; }
echo "Le provider AWS est déclaré et installé."
```
