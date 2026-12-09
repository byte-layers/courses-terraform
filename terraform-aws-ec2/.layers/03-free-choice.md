---
title: "03 - Demander une machine gratuite et son image"
description: "Compléter deux sources de données : aws_ec2_instance_types filtrée sur l'offre gratuite, et aws_ami pour la dernière image Amazon Linux 2023 ; lire leurs réponses par des outputs, sans rien créer."
---

## 03.1 - Demander à AWS les types gratuits et une image

> ℹ️ Une machine EC2 se décrit par deux choix. Son **type d'instance** fixe sa taille, processeurs et mémoire, et son prix. Son **AMI** (Amazon Machine Image) est l'image du disque de départ : le système installé. Plutôt que de les recopier depuis la console, vous allez les **demander** à AWS. Cette étape est un **objectif**.

<!-- goal: configure -->

> ℹ️ **Rappel : `resource` ou `data`.** Un bloc `resource` crée quelque chose. Un bloc **`data`**, une **source de données**, ne crée rien : il **lit** une information chez le fournisseur, à chaque `plan`, et la rend utilisable ailleurs sous l'adresse `data.<type>.<nom>`.

La première source, `aws_ec2_instance_types`, liste les types d'instance de la région qui passent ses filtres. Chaque bloc `filter` reçoit un `name`, le nom d'un critère de l'API EC2, et des `values` :

| Critère (`name`) | Pourquoi |
|---|---|
| `free-tier-eligible` | seulement les types de l'offre gratuite |
| `processor-info.supported-architecture` | des processeurs Intel ou AMD, comme l'image choisie plus bas |
| `instance-type` | la taille micro, la plus petite de l'offre gratuite ; `*` remplace n'importe quel début |

La liste des types gratuits dépend de l'âge du compte AWS : les comptes créés depuis le 15 juillet 2025 n'ont pas la même que les plus anciens. Le filtre `free-tier-eligible` vous évite de la connaître.

La seconde, `aws_ami`, cherche une image : `owners` dit qui l'édite, un `filter` porte sur son `name`, avec `*`, et `most_recent = true` prend la plus récente si plusieurs correspondent.

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-ec2/main.tf` avec ce contenu, et remplacez chaque `____`.

```hcl
data "aws_ec2_instance_types" "free" {
  filter {
    name   = "free-tier-eligible"
    values = ["____"] # le booléen, entre guillemets : l'API attend du texte
  }
  filter {
    name   = "processor-info.supported-architecture"
    values = ["____"] # l'architecture Intel / AMD 64 bits, voir le 📖
  }
  filter {
    name   = "instance-type"
    values = ["____"] # toutes les tailles micro : une étoile puis .micro
  }
}

data "aws_ami" "al2023" {
  most_recent = ____ # prendre la plus récente : un booléen
  owners      = ["____"] # l'éditeur des images Amazon Linux
  filter {
    name   = "name"
    values = ["____"] # al2023-ami-2023.<version>-x86_64, la version en *
  }
}
```

📖 [Provider AWS : aws_ec2_instance_types](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/ec2_instance_types#argument-reference) · [Filtres de DescribeInstanceTypes](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_DescribeInstanceTypes.html#API_DescribeInstanceTypes_RequestParameters) · [Provider AWS : aws_ami](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/ami#argument-reference)

```hint
Les filtres : `"true"`, `"x86_64"`, `"*.micro"`. L'image : `most_recent = true` (sans guillemets, c'est un booléen de Terraform), `owners = ["amazon"]`, `values = ["al2023-ami-2023.*-x86_64"]`.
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

```verify
D=~/byte-layers/terraform/aws-ec2
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
grep -q '____' main.tf && { echo "main.tf : il reste une valeur ____ à remplir."; exit 1; }
grep -A1 'name *= *"free-tier-eligible"' main.tf | grep -q '"true"' || { echo "main.tf : le filtre free-tier-eligible doit valoir \"true\"."; exit 1; }
grep -A1 'name *= *"processor-info' main.tf | grep -q '"x86_64"' || { echo "main.tf : le filtre d'architecture doit valoir x86_64, comme l'image."; exit 1; }
grep -A1 'name *= *"instance-type"' main.tf | grep -q '"\*\.micro"' || { echo "main.tf : le filtre instance-type doit valoir \"*.micro\"."; exit 1; }
grep -Eq 'most_recent *= *true' main.tf || { echo "main.tf : most_recent doit valoir true, sans guillemets."; exit 1; }
grep -Eq 'owners *= *\[ *"amazon" *\]' main.tf || { echo "main.tf : owners doit valoir [\"amazon\"]."; exit 1; }
TF=$(command -v terraform || command -v tofu)
"$TF" validate -no-color >/dev/null 2>&1 || { echo "terraform validate refuse main.tf : lancez-le pour lire l'erreur."; exit 1; }
echo "Les deux sources de données sont écrites."
```

## 03.2 - Lire les réponses d'AWS avec des outputs

<!-- goal: configure, run, observe -->

> ℹ️ **Rappel : `output`.** Un bloc `output` affiche une valeur à la fin de l'`apply`, et `terraform output` la relit plus tard. Sa `value` est une adresse : ici celle d'une source de données, suivie de l'attribut voulu.

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-ec2/outputs.tf` avec ce contenu, et remplacez chaque `____`.

```hcl
output "free_types" {
  value = data.aws_ec2_instance_types.free.____ # l'attribut qui liste les types, voir le 📖
}

output "ami" {
  value = data.aws_ami.al2023.____ # l'attribut qui donne le nom de l'image
}
```

📖 [aws_ec2_instance_types : Attribute Reference](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/ec2_instance_types#attribute-reference) · [aws_ami : Attribute Reference](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/ami#attribute-reference)

```hint
`instance_types` pour la première, `name` pour la seconde.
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

Répondez `yes` : `Resources: 0 added`. La liste et la version de l'image dépendent du compte et du jour ; un compte créé avant juillet 2025 voit `t2.micro` et `t3.micro`. Comparez avec votre prédiction : la liste n'est pas triée, et elle peut changer quand AWS ajoute un type.

Si Terraform répond `No valid credential sources found` ou `InvalidClientTokenId`, il ne trouve pas vos clés, ou elles sont fausses : relisez `~/.aws/credentials` (01.3).

> ⚖️ **Une image et un type qui changent tout seuls.** `most_recent = true` et une liste de types qui évolue font qu'un `apply` lancé dans un mois peut choisir une autre image ou un autre type, et donc proposer de remplacer la machine. En production, on fixe l'AMI par son identifiant et le type par son nom, et on les change exprès.

```verify
D=~/byte-layers/terraform/aws-ec2
TF=$(command -v terraform || command -v tofu)
[ -n "$TF" ] || { echo "Ni terraform ni tofu ne répondent."; exit 1; }
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
grep -q '____' outputs.tf && { echo "outputs.tf : il reste une valeur ____ à remplir."; exit 1; }
A=$("$TF" output -raw ami 2>/dev/null)
case "$A" in al2023-ami-*-x86_64) ;; *) echo "L'output ami ne donne pas une image al2023 x86_64 (« $A ») : vérifiez outputs.tf et le filtre de l'image, puis relancez terraform apply."; exit 1 ;; esac
T=$("$TF" output -json free_types 2>/dev/null | tr -d '[]" ' | tr ',' '\n' | grep .)
[ -n "$T" ] || { echo "L'output free_types est vide : vérifiez les trois filtres, puis relancez terraform apply."; exit 1; }
echo "$T" | grep -vq '\.micro$' && { echo "free_types contient d'autres tailles que micro : $(echo $T) ; vérifiez le filtre instance-type."; exit 1; }
echo "Terraform a trouvé une image et des types gratuits."
```
