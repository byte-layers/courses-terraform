---
title: "02 - Déclarer le provider AWS"
description: "Écrire le bloc required_providers du provider hashicorp/aws et le bloc provider qui fixe la région eu-west-3, puis lancer terraform init."
---

Comme les fichiers locaux du lab [Créer sa première ressource Terraform](https://byte-layers.com/fr/labs/terraform-first-config), AWS se pilote par un **provider** : `hashicorp/aws`, qui traduit chaque ressource en appels à l'API d'AWS. Cette étape est un **objectif**.

## 02.1 - Le provider et sa région

<!-- goal: configure, run -->

Créez le dossier du lab et placez-vous dedans :

```exec
mkdir -p ~/byte-layers/terraform/aws-ec2 && cd ~/byte-layers/terraform/aws-ec2
```

Le fichier `providers.tf` a deux blocs. Le bloc `terraform`, que vous connaissez, déclare le provider et épingle sa version : prenez la dernière listée sur sa page du registre, `6.75.0` au moment d'écrire ce lab. Le bloc **`provider "aws"`**, nouveau, règle le provider lui-même : ici, la **région** où créer les ressources. Les clés d'accès, elles, n'y figurent pas : le provider les lit seul dans `~/.aws/credentials`.

🚧 **À écrire** : créez `~/byte-layers/terraform/aws-ec2/providers.tf` à partir de ce squelette.

```hcl
terraform {
  required_providers {
    aws = {
      # TODO : source, l'adresse du provider AWS dans le registre
      # TODO : version, le numéro épinglé
    }
  }
}

provider "aws" {
  # TODO : region, le code de la région de Paris
}
```

📖 [Provider AWS : Example Usage](https://registry.terraform.io/providers/hashicorp/aws/latest/docs#example-usage) · [Les régions AWS](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)

```hint
Comme au lab 1 : `source  = "hashicorp/aws"` et `version = "6.75.0"`. Dans le bloc provider, `region = "eu-west-3"`.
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
terraform init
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
grep -Eq 'source *= *"hashicorp/aws"' "$D/providers.tf" || { echo "providers.tf : il manque source = \"hashicorp/aws\"."; exit 1; }
grep -Eq 'provider *"aws"' "$D/providers.tf" || { echo "providers.tf : il manque le bloc provider \"aws\"."; exit 1; }
grep -Eq 'region *= *"eu-west-3"' "$D/providers.tf" || { echo "providers.tf : region doit valoir \"eu-west-3\", la région de Paris."; exit 1; }
[ -d "$D/.terraform" ] || { echo "Pas de dossier .terraform : lancez terraform init dans $D."; exit 1; }
echo "Le provider AWS est déclaré et installé."
```
