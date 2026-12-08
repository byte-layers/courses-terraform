---
title: "04 - Le pare-feu et la machine"
description: "Déclarer deux variables (votre IP, le nom de la paire de clés), écrire un security group qui n'ouvre SSH qu'à votre IP, puis la ressource aws_instance avec le type et l'image choisis à l'étape 03 ; lire le plan, appliquer."
---

Vous avez le type et l'image. Il reste à créer la machine, et le **pare-feu** qui la protège. Cette étape est un **objectif**.

## 04.1 - Deux variables

<!-- goal: configure, secure -->

Une machine joignable depuis Internet reçoit des tentatives de connexion SSH en quelques minutes. Le pare-feu n'ouvrira donc le port 22 qu'à **une seule adresse** : la vôtre. Le service `checkip.amazonaws.com` vous la renvoie, telle qu'Internet la voit :

```exec
cd ~/byte-layers/terraform/aws-ec2 && curl -s https://checkip.amazonaws.com
```

Cette adresse change d'un réseau à l'autre, et d'un jour à l'autre chez certains fournisseurs d'accès : elle ne s'écrit pas en dur dans le code, elle devient une **variable**, `my_ip`. Le nom de la paire de clés en devient une autre, `key_name`, avec une valeur par défaut.

🚧 **À écrire** : créez `~/byte-layers/terraform/aws-ec2/variables.tf` à partir de ce squelette.

```hcl
variable "my_ip" {
  type        = string
  description = "Votre adresse IPv4 publique, la seule autorisée en SSH"
}

variable "key_name" {
  # TODO : type, une chaîne
  # TODO : description, à quoi sert la variable
  # TODO : default, le nom de la paire de clés créée en 01.3
}
```

📖 [Terraform : le bloc variable](https://developer.hashicorp.com/terraform/language/block/variable#default)

```hint
Sur le modèle de `my_ip` : `type = string`, une `description` libre, et `default = "byte-layers-lab"`.
```

````solution
`variables.tf` :

```hcl
variable "my_ip" {
  type        = string
  description = "Votre adresse IPv4 publique, la seule autorisée en SSH"
}

variable "key_name" {
  type        = string
  description = "Le nom de la paire de clés créée dans la console EC2"
  default     = "byte-layers-lab"
}
```
````

`my_ip` n'a pas de valeur par défaut : elle se donne dans un fichier **`terraform.tfvars`**, que Terraform lit seul à chaque `plan` et `apply`. Une ligne par variable, `nom = valeur`.

🚧 **À écrire** : créez `~/byte-layers/terraform/aws-ec2/terraform.tfvars` avec une seule ligne qui donne à `my_ip` l'adresse affichée par `curl`, entre guillemets.

📖 [Terraform : les fichiers de définition de variables](https://developer.hashicorp.com/terraform/language/values/variables#variable-definitions-tfvars-files)

```hint
Une ligne, avec votre adresse à vous : `my_ip = "146.70.40.173"`. Pas de `/32` ici : le security group l'ajoutera.
```

```verify
D=~/byte-layers/terraform/aws-ec2
grep -Eq 'variable *"my_ip"' "$D/variables.tf" 2>/dev/null || { echo "variables.tf : il manque la variable my_ip."; exit 1; }
grep -Eq 'variable *"key_name"' "$D/variables.tf" || { echo "variables.tf : il manque la variable key_name."; exit 1; }
grep -Eq 'default *= *"byte-layers-lab"' "$D/variables.tf" || { echo "variables.tf : key_name doit valoir par défaut \"byte-layers-lab\"."; exit 1; }
grep -Eq '^ *my_ip *= *"[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+"' "$D/terraform.tfvars" 2>/dev/null || { echo "terraform.tfvars : il manque my_ip = \"votre IP\"."; exit 1; }
echo "Les deux variables sont déclarées, votre IP est dans terraform.tfvars."
```

## 04.2 - Le security group et l'instance

<!-- goal: configure, secure -->

Sur AWS, le pare-feu d'une machine est un **security group** : une liste de règles d'entrée (`ingress`) et de sortie (`egress`). Tout ce qu'aucune règle n'autorise est refusé. Chaque règle `ingress` reçoit un port de début et de fin, un protocole, et les adresses autorisées, en notation **CIDR** : `146.70.40.173/32` désigne une seule adresse, le `/32` disant que ses 32 bits sont fixés.

La machine est une ressource **`aws_instance`**. Ses arguments :

| Argument | Ce qu'il reçoit |
|---|---|
| `ami` | l'identifiant de l'image : l'attribut `id` de `data.aws_ami.al2023` |
| `instance_type` | un type gratuit : le premier de la liste de l'étape 03, une fois triée avec `sort(…)[0]` |
| `key_name` | le nom de la paire de clés : `var.key_name` |
| `vpc_security_group_ids` | une liste d'identifiants de security groups : celui du bloc précédent |
| `tags` | des étiquettes ; `Name` donne son nom à la machine dans la console |

`sort` range une liste par ordre alphabétique, et `[0]` prend le premier élément : `t3.micro` avant `t8i.micro`. Sans `sort`, le choix suivrait l'ordre de la réponse d'AWS, qui n'est pas garanti.

Vous ne déclarez ni réseau ni sous-réseau : chaque région d'un compte a un **VPC par défaut**, un réseau privé déjà prêt, avec un sous-réseau par zone. AWS y place la machine et lui donne une **IP publique**. Le chemin d'une connexion SSH :

```text
 votre poste            Internet          région eu-west-3, VPC par défaut
 146.70.40.173  ──ssh, port 22──▶  [ security group ]  ──▶  instance t3.micro
                                    port 22 ouvert à          IP publique 15.188.48.175
                                    146.70.40.173/32
 un autre poste ──────────────────▶  ✗ ignoré
```

🚧 **À écrire** : ajoutez ces deux blocs à la fin de `~/byte-layers/terraform/aws-ec2/main.tf`, sous les deux sources de données.

```hcl
resource "aws_security_group" "ssh" {
  name        = "byte-layers-ssh"
  description = "SSH depuis une seule IP"
  ingress {
    description = "SSH"
    # TODO : from_port et to_port, le port de SSH
    # TODO : protocol, "tcp"
    # TODO : cidr_blocks, une liste : var.my_ip suivi de /32
  }
}

resource "aws_instance" "web" {
  # TODO : ami, l'id de l'image lue par data.aws_ami.al2023
  # TODO : instance_type, sort(…)[0] sur la liste de l'étape 03
  # TODO : key_name, la variable
  # TODO : vpc_security_group_ids, une liste avec l'id du security group
  tags = {
    Name = "byte-layers-lab"
  }
}
```

📖 [Provider AWS : aws_security_group, ingress](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/security_group#ingress) · [Provider AWS : aws_instance](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/instance#argument-reference) · [Terraform : sort](https://developer.hashicorp.com/terraform/language/functions/sort)

```hint
Dans `ingress` : `from_port = 22`, `to_port = 22`, `protocol = "tcp"`, `cidr_blocks = ["${var.my_ip}/32"]`. Dans l'instance : `ami = data.aws_ami.al2023.id`, `instance_type = sort(data.aws_ec2_instance_types.free.instance_types)[0]`, `key_name = var.key_name`, `vpc_security_group_ids = [aws_security_group.ssh.id]`.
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

resource "aws_security_group" "ssh" {
  name        = "byte-layers-ssh"
  description = "SSH depuis une seule IP"
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }
}

resource "aws_instance" "web" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = sort(data.aws_ec2_instance_types.free.instance_types)[0]
  key_name               = var.key_name
  vpc_security_group_ids = [aws_security_group.ssh.id]
  tags = {
    Name = "byte-layers-lab"
  }
}
```
````

Ce security group n'a aucune règle `egress` : Terraform retire celle qu'AWS met par défaut. La machine répond à vos connexions SSH, mais ne peut rien télécharger sur Internet. Ce lab n'en a pas besoin.

```verify
D=~/byte-layers/terraform/aws-ec2
grep -Eq 'resource *"aws_security_group" *"ssh"' "$D/main.tf" || { echo "main.tf : il manque resource \"aws_security_group\" \"ssh\"."; exit 1; }
grep -Eq 'from_port *= *22' "$D/main.tf" || { echo "main.tf : la règle ingress doit commencer au port 22."; exit 1; }
grep -E 'cidr_blocks' "$D/main.tf" | grep 'var\.my_ip' | grep -q '/32' || { echo "main.tf : cidr_blocks doit autoriser var.my_ip suivie de /32."; exit 1; }
grep -Eq 'resource *"aws_instance" *"web"' "$D/main.tf" || { echo "main.tf : il manque resource \"aws_instance\" \"web\"."; exit 1; }
grep -Eq 'ami *= *data\.aws_ami\.al2023\.id' "$D/main.tf" || { echo "main.tf : ami doit valoir data.aws_ami.al2023.id."; exit 1; }
grep -Eq 'instance_type *= *sort\( *data\.aws_ec2_instance_types\.free\.instance_types *\)\[0\]' "$D/main.tf" || { echo "main.tf : instance_type doit prendre sort(…)[0] sur la liste des types gratuits."; exit 1; }
grep -Eq 'vpc_security_group_ids *= *\[ *aws_security_group\.ssh\.id *\]' "$D/main.tf" || { echo "main.tf : vpc_security_group_ids doit citer aws_security_group.ssh.id."; exit 1; }
echo "Le security group et l'instance sont écrits."
```

## 04.3 - Les sorties, puis l'apply

<!-- goal: configure, run, observe -->

Pour vous connecter, il vous faudra l'IP publique de la machine, connue seulement après sa création. Cette partie est **moins guidée** : les outputs, vous en avez écrit à l'étape 03, et l'interpolation `${…}` au lab 1.

🚧 **À écrire** : ajoutez ces trois outputs à la fin de `~/byte-layers/terraform/aws-ec2/outputs.tf`.

```hcl
output "instance_type" {
  value = aws_instance.web.instance_type
}

output "public_ip" {
  # TODO : value, l'IP publique de l'instance
}

output "ssh_command" {
  # TODO : value, la commande ssh complète vers la machine, prête
  #        à copier : la clé de 01.3, l'utilisateur ec2-user, l'IP
}
```

📖 [Provider AWS : aws_instance, Attribute Reference](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/instance#attribute-reference)

```hint
`value = aws_instance.web.public_ip`, puis `value = "ssh -i ~/.ssh/byte-layers-lab.pem ec2-user@${aws_instance.web.public_ip}"`. `ec2-user` est l'utilisateur des images Amazon Linux.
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

output "instance_type" {
  value = aws_instance.web.instance_type
}

output "public_ip" {
  value = aws_instance.web.public_ip
}

output "ssh_command" {
  value = "ssh -i ~/.ssh/byte-layers-lab.pem ec2-user@${aws_instance.web.public_ip}"
}
```
````

Lisez le plan avant d'appliquer : c'est lui qui dit ce qui sera créé, et donc payé.

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform plan
```

Deux créations, et le type déjà connu, puisqu'il vient d'une source de données lue au plan :

```text
  # aws_instance.web will be created
  + resource "aws_instance" "web" {
      + ami                                  = "ami-062d2f6b24009ad76"
      + instance_type                        = "t3.micro"
      + public_ip                            = (known after apply)
...
  # aws_security_group.ssh will be created
...
Plan: 2 to add, 0 to change, 0 to destroy.
```

Appliquez, et répondez `yes` quand Terraform le demande :

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform apply
```

Le security group est créé d'abord : l'instance cite son `id`, Terraform en déduit l'ordre. La machine démarre en une quinzaine de secondes :

```text
aws_security_group.ssh: Creation complete after 2s [id=sg-0bccf9b4f02baca5e]
aws_instance.web: Creating...
aws_instance.web: Creation complete after 14s [id=i-0224a5a6585dd5454]

Apply complete! Resources: 2 added, 0 changed, 0 destroyed.

Outputs:
...
instance_type = "t3.micro"
public_ip = "15.188.48.175"
ssh_command = "ssh -i ~/.ssh/byte-layers-lab.pem ec2-user@15.188.48.175"
```

Dans la console, **EC2**, puis **Instances**, région de Paris : la machine `byte-layers-lab` est là, à l'état **Running**.

Si l'apply échoue sur `No subnets found for the default VPC`, le VPC par défaut de votre compte a perdu ses sous-réseaux : dans la console, **VPC**, puis **Subnets**, **Actions**, **Create default subnet**, pour une zone de Paris, puis relancez l'apply.

```verify
D=~/byte-layers/terraform/aws-ec2
TF=$(command -v terraform || command -v tofu)
[ -n "$TF" ] || { echo "Ni terraform ni tofu ne répondent."; exit 1; }
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
grep -Eq '^ *my_ip *= *"[0-9.]+"' terraform.tfvars 2>/dev/null || { echo "terraform.tfvars : il manque my_ip = \"votre IP\" (04.1)."; exit 1; }
grep -q '/32' main.tf || { echo "main.tf : le security group doit n'autoriser que votre IP, en /32."; exit 1; }
grep -Eq 'cidr_blocks *= *\[ *"0\.0\.0\.0/0"' main.tf && { echo "main.tf : 0.0.0.0/0 ouvre SSH au monde entier ; n'autorisez que votre IP."; exit 1; }
L=$("$TF" state list 2>/dev/null)
echo "$L" | grep -qx 'aws_security_group.ssh' || { echo "Le state ne contient pas aws_security_group.ssh : lancez terraform apply et répondez yes."; exit 1; }
echo "$L" | grep -qx 'aws_instance.web' || { echo "Le state ne contient pas aws_instance.web : terraform apply est-il allé au bout ?"; exit 1; }
"$TF" output -raw public_ip 2>/dev/null | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$' || { echo "L'output public_ip ne donne pas d'adresse : relisez outputs.tf, puis relancez terraform apply."; exit 1; }
"$TF" output -raw ssh_command 2>/dev/null | grep -Eq '^ssh -i ~/\.ssh/byte-layers-lab\.pem ec2-user@[0-9.]+$' || { echo "L'output ssh_command ne donne pas « ssh -i ~/.ssh/byte-layers-lab.pem ec2-user@<ip> » : relisez outputs.tf, puis relancez terraform apply."; exit 1; }
echo "La machine $("$TF" output -raw instance_type) tourne, IP publique $("$TF" output -raw public_ip)."
```
