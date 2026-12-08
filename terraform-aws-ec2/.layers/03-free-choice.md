---
title: "03 - Choisir une machine gratuite et son image"
description: "Écrire deux sources de données : aws_ec2_instance_types filtrée sur l'offre gratuite, et aws_ami pour la dernière image Amazon Linux 2023 ; lire leurs réponses par des outputs, sans rien créer."
---

Une machine EC2 se décrit par deux choix. Son **type d'instance** fixe sa taille, processeurs et mémoire, et son prix. Son **AMI** (Amazon Machine Image) est l'image du disque de départ : le système installé. Plutôt que de les recopier depuis la console, vous allez les **demander** à AWS. Cette étape est un **objectif**.

## 03.1 - Deux sources de données

<!-- goal: configure, observe -->

Un bloc `resource` crée quelque chose. Un bloc **`data`**, une **source de données**, ne crée rien : il **lit** une information chez le fournisseur, à chaque `plan`, et la rend utilisable ailleurs, sous l'adresse `data.<type>.<nom>`.

La première, `aws_ec2_instance_types`, liste les types d'instance de la région qui passent ses filtres. Chaque bloc `filter` reçoit un `name`, le nom d'un critère de l'API EC2, et des `values`. Trois filtres suffisent :

| Critère (`name`) | Valeur | Pourquoi |
|---|---|---|
| `free-tier-eligible` | `"true"` | seulement les types de l'offre gratuite |
| `processor-info.supported-architecture` | `"x86_64"` | des processeurs Intel ou AMD, comme l'image choisie plus bas |
| `instance-type` | `"*.micro"` | la plus petite taille ; `*` remplace n'importe quel début |

La liste des types gratuits dépend de l'âge du compte AWS : les comptes créés depuis le 15 juillet 2025 n'ont pas la même que les plus anciens. Le filtre `free-tier-eligible` vous évite de la connaître.

La seconde, `aws_ami`, cherche une image. Ses arguments : `owners`, qui en est l'éditeur, ici `"amazon"` ; un `filter` sur le `name` de l'image, avec `*` ; et `most_recent = true`, pour prendre la plus récente si plusieurs correspondent. Les images Amazon Linux 2023 pour x86_64 se nomment `al2023-ami-2023.<version>-kernel-<noyau>-x86_64`.

🚧 **À écrire** : créez `~/byte-layers/terraform/aws-ec2/main.tf` à partir de ce squelette.

```hcl
data "aws_ec2_instance_types" "free" {
  filter {
    name   = "free-tier-eligible"
    values = ["true"]
  }
  # TODO : un filter sur processor-info.supported-architecture, x86_64
  # TODO : un filter sur instance-type, toutes les tailles micro
}

data "aws_ami" "al2023" {
  # TODO : most_recent, pour la plus récente
  # TODO : owners, une liste avec l'éditeur amazon
  filter {
    name   = "name"
    # TODO : values, le motif du nom d'Amazon Linux 2023 x86_64
  }
}
```

📖 [Provider AWS : aws_ec2_instance_types](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/ec2_instance_types#argument-reference) · [Filtres de DescribeInstanceTypes](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_DescribeInstanceTypes.html#API_DescribeInstanceTypes_RequestParameters) · [Provider AWS : aws_ami](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/ami#argument-reference)

```hint
Les deux filtres manquants suivent le modèle du premier : `name = "processor-info.supported-architecture"`, `values = ["x86_64"]`, puis `name = "instance-type"`, `values = ["*.micro"]`. Pour l'image : `most_recent = true`, `owners = ["amazon"]` et `values = ["al2023-ami-2023.*-x86_64"]`.
```

````solution
`main.tf` :

```hcl
data "aws_ec2_instance_types" "free" {
  filter {
    name   = "free-tier-eligible"
    values = ["true"]
  }
  filter {
    name   = "processor-info.supported-architecture"
    values = ["x86_64"]
  }
  filter {
    name   = "instance-type"
    values = ["*.micro"]
  }
}

data "aws_ami" "al2023" {
  most_recent = true
  owners      = ["amazon"]
  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-x86_64"]
  }
}
```
````

Pour voir ce que lisent ces sources, deux **outputs** : un bloc `output` affiche une valeur à la fin de l'`apply`, et `terraform output` la relit plus tard. La liste des types est l'attribut `instance_types` de la première source, le nom de l'image l'attribut `name` de la seconde.

🚧 **À écrire** : créez `~/byte-layers/terraform/aws-ec2/outputs.tf` à partir de ce squelette.

```hcl
output "free_types" {
  value = data.aws_ec2_instance_types.free.instance_types
}

output "ami" {
  # TODO : value, l'attribut name de la source data.aws_ami.al2023
}
```

📖 [Terraform : le bloc output](https://developer.hashicorp.com/terraform/language/block/output#value)

```hint
`value = data.aws_ami.al2023.name` : l'adresse de la source, puis l'attribut voulu.
```

````solution
`outputs.tf` :

```hcl
output "free_types" {
  value = data.aws_ec2_instance_types.free.instance_types
}

output "ami" {
  value = data.aws_ami.al2023.name
}
```
````

Avant de lancer, une prédiction : combien de types gratuits, en `micro` et en x86_64, la région de Paris va-t-elle vous proposer ? Notez votre réponse. Puis lancez un `apply` :

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform apply
```

C'est le premier contact avec AWS : vos clés d'accès servent ici. Le plan ne crée rien, il annonce seulement des outputs :

```text
Changes to Outputs:
  + ami        = "al2023-ami-2023.12.20261204.0-kernel-6.12-x86_64"
  + free_types = [
      + "t8i.micro",
      + "t3.micro",
    ]

You can apply this plan to save these new output values to the Terraform
state, without changing any real infrastructure.
```

Répondez `yes` : `Resources: 0 added`. La liste et la version de l'image dépendent de votre compte et du jour. Un compte créé avant juillet 2025 voit `t2.micro` et `t3.micro`. Comparez avec votre prédiction : la liste n'est pas triée, et elle peut changer quand AWS ajoute un type.

Si Terraform répond `No valid credential sources found` ou `InvalidClientTokenId`, il ne trouve pas vos clés, ou elles sont fausses : relisez `~/.aws/credentials` (01.2).

```verify
D=~/byte-layers/terraform/aws-ec2
TF=$(command -v terraform || command -v tofu)
[ -n "$TF" ] || { echo "Ni terraform ni tofu ne répondent."; exit 1; }
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
grep -Eq 'data *"aws_ec2_instance_types" *"free"' main.tf || { echo "main.tf : il manque data \"aws_ec2_instance_types\" \"free\"."; exit 1; }
grep -q 'free-tier-eligible' main.tf || { echo "main.tf : il manque le filtre free-tier-eligible."; exit 1; }
grep -Eq 'name *= *"processor-info\.supported-architecture"' main.tf || { echo "main.tf : il manque le filtre processor-info.supported-architecture."; exit 1; }
grep -A1 'name *= *"processor-info' main.tf | grep -q '"x86_64"' || { echo "main.tf : le filtre d'architecture doit valoir x86_64, comme l'image."; exit 1; }
grep -Eq 'name *= *"instance-type"' main.tf || { echo "main.tf : il manque le filtre instance-type, sur les tailles micro."; exit 1; }
grep -Eq 'data *"aws_ami" *"al2023"' main.tf || { echo "main.tf : il manque data \"aws_ami\" \"al2023\"."; exit 1; }
A=$("$TF" output -raw ami 2>/dev/null)
case "$A" in al2023-ami-*-x86_64) ;; *) echo "L'output ami ne donne pas une image al2023 x86_64 (« $A ») : vérifiez le filtre de l'image, puis relancez terraform apply."; exit 1 ;; esac
T=$("$TF" output -json free_types 2>/dev/null | tr -d '[]" ' | tr ',' '\n' | grep .)
[ -n "$T" ] || { echo "L'output free_types est vide : vérifiez les trois filtres, puis relancez terraform apply."; exit 1; }
echo "$T" | grep -vq '\.micro$' && { echo "free_types contient d'autres tailles que micro : $(echo $T) ; vérifiez le filtre instance-type."; exit 1; }
echo "Terraform a trouvé une image et des types gratuits."
```
