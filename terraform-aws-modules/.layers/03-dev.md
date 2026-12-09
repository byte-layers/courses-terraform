---
title: "03 - Appeler le module depuis dev"
description: "Écrire l'environnement dev : provider, variables, appel du module ec2, sorties, valeurs de dev dans dev.tfvars et valeurs personnelles dans terraform.tfvars ; init, plan avec -var-file, apply, puis SSH."
---

## 03.1 - Écrire l'environnement dev

> ℹ️ `environments/dev` est un **module racine** : on y lance Terraform. Il déclare le provider, appelle le module `ec2` et rend ses sorties. Cette étape est un **objectif**.

<!-- goal: configure -->

Créez `~/byte-layers/terraform/aws-gitops/environments/dev/providers.tf`, le même que dans le lab EC2, donné tel quel :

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

Puis `environments/dev/variables.tf`, donné aussi : l'environnement déclare les variables qu'il passera au module.

```hcl
variable "learner" {
  type = string
}

variable "my_ip" {
  type = string
}

variable "environment" {
  type = string
}

variable "size" {
  type = string
}
```

> ℹ️ **Rappel : le bloc `module`.** Il donne un nom à l'appel, la `source`, le chemin du dossier du module, puis une valeur pour chaque variable du module : obligatoire si elle n'a pas de valeur par défaut, possible sinon. Un output du module se lit par `module.<nom>.<output>`.

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-gitops/environments/dev/main.tf` et `outputs.tf` avec ces contenus, et remplacez chaque `____`. Pour `main.tf` :

```hcl
module "ec2" {
  source      = "____" # le chemin de modules/ec2 depuis ce dossier : ".." deux fois
  learner     = ____ # la variable du même nom, déclarée dans variables.tf
  my_ip       = var.my_ip
  environment = ____ # la variable du même nom
  size        = var.size
}
```

Pour `outputs.tf`, qui rend les sorties du module :

```hcl
output "instance_type" {
  value = module.ec2.instance_type
}

output "public_ip" {
  value = ____ # l'output public_ip du module ec2
}

output "ssh_command" {
  value = ____ # l'output ssh_command du module ec2
}
```

📖 [Terraform : le bloc module](https://developer.hashicorp.com/terraform/language/block/module) · [Les sources locales](https://developer.hashicorp.com/terraform/language/modules/sources#local-paths)

```hint
`source = "../../modules/ec2"` : `..` remonte à `environments/`, le second à `aws-gitops/`. Puis `learner = var.learner`, `environment = var.environment`, `value = module.ec2.public_ip` et `value = module.ec2.ssh_command`.
```

````solution
`environments/dev/main.tf` :

```hcl
module "ec2" {
  source      = "../../modules/ec2"
  learner     = var.learner
  my_ip       = var.my_ip
  environment = var.environment
  size        = var.size
}
```

`environments/dev/outputs.tf` :

```hcl
output "instance_type" {
  value = module.ec2.instance_type
}

output "public_ip" {
  value = module.ec2.public_ip
}

output "ssh_command" {
  value = module.ec2.ssh_command
}
```
````

Restent les valeurs, dans deux fichiers. `dev.tfvars` porte ce qui fait **dev** : son nom et sa taille. `terraform.tfvars` porte ce qui est à **vous**, votre nom et votre IP. Terraform le lit automatiquement. Le lab suivant le gardera hors de Git.

🚧 **À compléter** : créez `environments/dev/dev.tfvars` et `environments/dev/terraform.tfvars` avec ces contenus, et remplacez chaque `____`. Pour `dev.tfvars` :

```hcl
environment = "____" # le nom de cet environnement
size        = "____" # la plus petite taille
```

Pour `terraform.tfvars`, vos valeurs à vous :

```hcl
learner = "____" # votre nom, celui de votre clé .pem
my_ip   = "____" # curl -s https://checkip.amazonaws.com
```

````solution
`environments/dev/dev.tfvars` :

```hcl
environment = "dev"
size        = "micro"
```

`environments/dev/terraform.tfvars`, avec vos valeurs à vous :

```hcl
learner = "alice"
my_ip   = "203.0.113.10"
```
````

```verify
D=~/byte-layers/terraform/aws-gitops/environments/dev
for f in providers.tf variables.tf main.tf outputs.tf dev.tfvars terraform.tfvars; do [ -f "$D/$f" ] || { echo "Pas de $D/$f."; exit 1; }; grep -q '____' "$D/$f" && { echo "environments/dev/$f : il reste une valeur ____ à remplir."; exit 1; }; done
grep -Eq 'source *= *"\.\./\.\./modules/ec2"' "$D/main.tf" || { echo "environments/dev/main.tf : source doit valoir \"../../modules/ec2\"."; exit 1; }
grep -Eq '^ *learner *= *var\.learner' "$D/main.tf" || { echo "environments/dev/main.tf : learner doit valoir var.learner."; exit 1; }
grep -Eq '^ *environment *= *var\.environment' "$D/main.tf" || { echo "environments/dev/main.tf : environment doit valoir var.environment."; exit 1; }
grep -Eq 'value *= *module\.ec2\.ssh_command' "$D/outputs.tf" || { echo "environments/dev/outputs.tf : ssh_command doit valoir module.ec2.ssh_command."; exit 1; }
grep -Eq 'value *= *module\.ec2\.public_ip' "$D/outputs.tf" || { echo "environments/dev/outputs.tf : public_ip doit valoir module.ec2.public_ip."; exit 1; }
grep -Eq '^ *environment *= *"dev"' "$D/dev.tfvars" || { echo "environments/dev/dev.tfvars : environment doit valoir \"dev\"."; exit 1; }
grep -Eq '^ *size *= *"micro"' "$D/dev.tfvars" || { echo "environments/dev/dev.tfvars : size doit valoir \"micro\", la plus petite taille."; exit 1; }
N=$(sed -nE 's/^ *learner *= *"([a-z0-9._-]+)".*/\1/p' "$D/terraform.tfvars")
[ -f ~/.ssh/"$N".pem ] || { echo "environments/dev/terraform.tfvars : learner doit être le nom de votre clé, ~/.ssh/<nom>.pem."; exit 1; }
echo "L'environnement dev est écrit."
```

## 03.2 - Appliquer dev et s'y connecter

<!-- goal: run, observe -->

Placez-vous dans le dossier de dev et initialisez-le : `init` télécharge le provider et prépare le module.

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform init
```

Terraform annonce le module avant le provider :

```text
Initializing modules...
- ec2 in ../../modules/ec2
Initializing provider plugins...
```

Lisez le plan, avec les valeurs de dev. `-var-file=dev.tfvars` ajoute les valeurs de dev à celles de `terraform.tfvars`, lu automatiquement :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform plan -var-file=dev.tfvars
```

Les ressources ont pris une adresse plus longue : celle de l'appel, puis celle de la ressource dans le module.

```text
  # module.ec2.aws_instance.web will be created
...
  # module.ec2.aws_security_group.ssh will be created
...
Plan: 2 to add, 0 to change, 0 to destroy.
```

Appliquez avec les mêmes valeurs, et répondez `yes` :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform apply -var-file=dev.tfvars
```

Les outputs de dev reprennent ceux du module :

```text
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.

Outputs:

instance_type = "t3.micro"
public_ip = "15.237.110.42"
ssh_command = "ssh -i ~/.ssh/alice.pem ec2-user@15.237.110.42"
```

Le type dépend de l'âge du compte : `t3.micro` ici, `t2.micro` sur un compte plus ancien, par exemple. Connectez-vous avec la commande affichée par `terraform output -raw ssh_command`, comme au lab EC2, puis `exit`.

```verify
D=~/byte-layers/terraform/aws-gitops/environments/dev
TF=$(command -v terraform || command -v tofu)
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
"$TF" state list 2>/dev/null | grep -qx 'module.ec2.aws_instance.web' || { echo "Le state de dev ne contient pas module.ec2.aws_instance.web : lancez terraform apply -var-file=dev.tfvars."; exit 1; }
N=$(sed -nE 's/^ *learner *= *"([^"]+)".*/\1/p' terraform.tfvars)
IP=$("$TF" output -raw public_ip 2>/dev/null)
U=$(ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o LogLevel=ERROR -o ConnectTimeout=10 -i ~/.ssh/"$N".pem ec2-user@"$IP" whoami 2>&1)
[ "$U" = "ec2-user" ] || { echo "La connexion SSH à $IP échoue : $U"; exit 1; }
echo "La machine de dev tourne, et vous y entrez en SSH."
```
