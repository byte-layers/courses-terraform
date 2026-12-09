---
title: "02 - Écrire le module ec2"
description: "Déplacer les sources de données, le security group et l'instance du lab EC2 dans modules/ec2, rendre l'environnement et la taille variables, puis déclarer les entrées et les sorties du module."
---

## 02.1 - Déplacer la machine et son pare-feu dans le module

> ℹ️ **Cette étape.** Le module reprend le code du lab EC2. Ce qui change : il ne connaît ni votre nom, ni votre IP, ni son environnement ; tout lui arrive par ses variables. Cette étape est un **objectif**.

<!-- goal: configure -->

Deux choses deviennent variables, en plus de votre nom et de votre IP. L'**environnement**, `dev` ou `prod`, entre dans le nom de chaque ressource : deux environnements d'un même compte ne doivent pas se disputer un nom. La **taille**, `micro` ou `small`, sert de filtre : la source de données ne renvoie que les types gratuits de cette taille.

> ℹ️ **Rappel : l'interpolation.** `"${var.learner}-ssh"` insère la valeur d'une variable dans une chaîne. Plusieurs se suivent sans problème : `"${var.a}-${var.b}"`.

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-gitops/modules/ec2/main.tf` avec ce contenu, et remplacez chaque `____`.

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
    values = ["____"] # *. suivi de la variable size, interpolée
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

resource "aws_security_group" "ssh" {
  name        = "____" # learner, environment, puis -ssh, séparés par des tirets
  description = "SSH depuis une seule IP"
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }
  tags = {
    Owner       = var.learner
    Environment = ____ # la variable de l'environnement
  }
}

resource "aws_instance" "web" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = sort(data.aws_ec2_instance_types.free.instance_types)[0]
  key_name               = var.learner
  vpc_security_group_ids = [aws_security_group.ssh.id]
  tags = {
    Name        = "____" # learner puis environment, séparés par un tiret
    Owner       = var.learner
    Environment = var.environment
  }
}
```

📖 [Terraform : l'interpolation de chaînes](https://developer.hashicorp.com/terraform/language/expressions/strings#interpolation)

```hint
`values = ["*.${var.size}"]`, `name = "${var.learner}-${var.environment}-ssh"`, `Environment = var.environment`, `Name = "${var.learner}-${var.environment}"`.
```

````solution
`modules/ec2/main.tf` :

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
    values = ["*.${var.size}"]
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

resource "aws_security_group" "ssh" {
  name        = "${var.learner}-${var.environment}-ssh"
  description = "SSH depuis une seule IP"
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }
  tags = {
    Owner       = var.learner
    Environment = var.environment
  }
}

resource "aws_instance" "web" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = sort(data.aws_ec2_instance_types.free.instance_types)[0]
  key_name               = var.learner
  vpc_security_group_ids = [aws_security_group.ssh.id]
  tags = {
    Name        = "${var.learner}-${var.environment}"
    Owner       = var.learner
    Environment = var.environment
  }
}
```
````

Le module n'a pas de bloc `provider` : il utilise celui du module racine qui l'appelle, avec sa région.

```verify
F=~/byte-layers/terraform/aws-gitops/modules/ec2/main.tf
[ -f "$F" ] || { echo "Pas de $F."; exit 1; }
grep -q '____' "$F" && { echo "modules/ec2/main.tf : il reste une valeur ____ à remplir."; exit 1; }
grep -q '"\*\.${var.size}"' "$F" || { echo "modules/ec2/main.tf : le filtre instance-type doit valoir [\"*.\${var.size}\"]."; exit 1; }
grep -q 'name *= *"${var.learner}-${var.environment}-ssh"' "$F" || { echo "modules/ec2/main.tf : le security group doit s'appeler \"\${var.learner}-\${var.environment}-ssh\"."; exit 1; }
grep -q 'Name *= *"${var.learner}-${var.environment}"' "$F" || { echo "modules/ec2/main.tf : l'étiquette Name doit valoir \"\${var.learner}-\${var.environment}\"."; exit 1; }
grep -Eq 'Environment *= *var\.environment' "$F" || { echo "modules/ec2/main.tf : l'étiquette Environment doit valoir var.environment."; exit 1; }
echo "Les ressources sont dans le module."
```

## 02.2 - Déclarer les entrées et les sorties du module

<!-- goal: configure -->

Le module reçoit quatre valeurs : votre nom, votre IP, l'environnement et la taille. La taille a une valeur par défaut, `micro` : un appel qui ne la donne pas reçoit la plus petite machine. Il rend trois valeurs : le type choisi, l'IP publique et la commande SSH.

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-gitops/modules/ec2/variables.tf` avec ce contenu, et remplacez le `____`.

```hcl
variable "learner" {
  type        = string
  description = "Votre nom : celui de la paire de clés, en minuscules"
}

variable "my_ip" {
  type        = string
  description = "Votre adresse IPv4 publique, la seule autorisée en SSH"
}

variable "environment" {
  type        = string
  description = "Le nom de l'environnement : dev, prod"
}

variable "size" {
  type        = string
  description = "La taille de la machine : micro, small"
  default     = "____" # la plus petite taille, sans le *.
}
```

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-gitops/modules/ec2/outputs.tf` avec ce contenu, et remplacez chaque `____`.

```hcl
output "instance_type" {
  value = aws_instance.web.instance_type
}

output "public_ip" {
  value = ____ # l'attribut public_ip de l'instance web
}

output "ssh_command" {
  value = "ssh -i ~/.ssh/${var.learner}.pem ec2-user@${____}" # la même IP
}
```

📖 [Terraform : le bloc variable](https://developer.hashicorp.com/terraform/language/block/variable#default) · [Terraform : le bloc output](https://developer.hashicorp.com/terraform/language/block/output#value)

```hint
`default = "micro"`, puis `value = aws_instance.web.public_ip`, et la même adresse dans `${aws_instance.web.public_ip}`.
```

````solution
`modules/ec2/variables.tf` :

```hcl
variable "learner" {
  type        = string
  description = "Votre nom : celui de la paire de clés, en minuscules"
}

variable "my_ip" {
  type        = string
  description = "Votre adresse IPv4 publique, la seule autorisée en SSH"
}

variable "environment" {
  type        = string
  description = "Le nom de l'environnement : dev, prod"
}

variable "size" {
  type        = string
  description = "La taille de la machine : micro, small"
  default     = "micro"
}
```

`modules/ec2/outputs.tf` :

```hcl
output "instance_type" {
  value = aws_instance.web.instance_type
}

output "public_ip" {
  value = aws_instance.web.public_ip
}

output "ssh_command" {
  value = "ssh -i ~/.ssh/${var.learner}.pem ec2-user@${aws_instance.web.public_ip}"
}
```
````

```verify
D=~/byte-layers/terraform/aws-gitops/modules/ec2
for f in variables.tf outputs.tf; do [ -f "$D/$f" ] || { echo "Pas de $D/$f."; exit 1; }; grep -q '____' "$D/$f" && { echo "modules/ec2/$f : il reste une valeur ____ à remplir."; exit 1; }; done
for v in learner my_ip environment size; do grep -Eq "variable *\"$v\"" "$D/variables.tf" || { echo "modules/ec2/variables.tf : il manque la variable $v."; exit 1; }; done
grep -Eq 'default *= *"micro"' "$D/variables.tf" || { echo "modules/ec2/variables.tf : size doit valoir \"micro\" par défaut."; exit 1; }
grep -Eq 'value *= *aws_instance\.web\.public_ip' "$D/outputs.tf" || { echo "modules/ec2/outputs.tf : public_ip doit valoir aws_instance.web.public_ip."; exit 1; }
grep -q 'ec2-user@${aws_instance.web.public_ip}' "$D/outputs.tf" || { echo "modules/ec2/outputs.tf : ssh_command doit finir par ec2-user@\${aws_instance.web.public_ip}."; exit 1; }
echo "Le module a ses entrées et ses sorties."
```
