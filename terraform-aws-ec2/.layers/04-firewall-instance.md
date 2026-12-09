---
title: "04 - Ouvrir SSH et créer la machine"
description: "Déclarer votre nom et votre IP en variables, compléter un security group qui n'ouvre SSH qu'à votre IP, puis la ressource aws_instance avec le type et l'image de l'étape 03 ; lire le plan, appliquer."
---

## 04.1 - Déclarer votre nom et votre IP en variables

> ℹ️ À l'étape 03, vous avez choisi le type et l'image. Il reste à créer la machine, et le **pare-feu** qui la protège. Cette étape est un **objectif**.

<!-- goal: configure, secure -->

Une machine joignable depuis Internet reçoit des tentatives de connexion SSH en quelques minutes. Le pare-feu n'ouvrira donc le port 22 qu'à **une seule adresse** : la vôtre. Le service `checkip.amazonaws.com` vous la renvoie, telle qu'Internet la voit :

```exec
cd ~/byte-layers/terraform/aws-ec2 && curl -s https://checkip.amazonaws.com
```

Cette adresse change d'un réseau à l'autre : elle ne s'écrit pas en dur dans le code, elle devient une **variable**, `my_ip`. Votre nom en devient une autre, `learner` : il nommera le pare-feu, désignera votre paire de clés et étiquettera la machine, pour que deux apprenants d'un même compte ne se marchent pas dessus.

Créez `~/byte-layers/terraform/aws-ec2/variables.tf` avec ce contenu, donné tel quel :

```hcl
variable "learner" {
  type        = string
  description = "Votre nom : celui de la paire de clés, en minuscules"
}

variable "my_ip" {
  type        = string
  description = "Votre adresse IPv4 publique, la seule autorisée en SSH"
}
```

> ℹ️ **Rappel : variables et `terraform.tfvars`.** Une variable sans `default` doit recevoir une valeur. Terraform lit automatiquement, sans option, à chaque `plan` et `apply`, le fichier **`terraform.tfvars`** du dossier : une ligne `nom = valeur` par variable. On y met ce qui change d'une personne ou d'un poste à l'autre.

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-ec2/terraform.tfvars` avec ces deux lignes, et remplacez chaque `____`.

```hcl
learner = "____" # votre nom, celui de votre clé .pem (01.4)
my_ip   = "____" # l'adresse affichée par curl, sans /32
```

📖 [Terraform : les fichiers de définition de variables](https://developer.hashicorp.com/terraform/language/values/variables#variable-definitions-tfvars-files)

````solution
`terraform.tfvars`, avec vos valeurs à vous :

```hcl
learner = "alice"
my_ip   = "203.0.113.10"
```
````

```verify
D=~/byte-layers/terraform/aws-ec2
grep -Eq 'variable *"learner"' "$D/variables.tf" 2>/dev/null || { echo "variables.tf : il manque la variable learner."; exit 1; }
grep -Eq 'variable *"my_ip"' "$D/variables.tf" || { echo "variables.tf : il manque la variable my_ip."; exit 1; }
grep -q '____' "$D/terraform.tfvars" 2>/dev/null && { echo "terraform.tfvars : il reste une valeur ____ à remplir."; exit 1; }
N=$(sed -nE 's/^ *learner *= *"([a-z0-9._-]+)".*/\1/p' "$D/terraform.tfvars" 2>/dev/null)
[ -n "$N" ] || { echo "terraform.tfvars : il manque learner = \"votre nom\", en minuscules, sans espace."; exit 1; }
[ -f ~/.ssh/"$N".pem ] || { echo "Pas de ~/.ssh/$N.pem : learner doit être le nom de votre clé privée (01.4)."; exit 1; }
grep -Eq '^ *my_ip *= *"[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+"' "$D/terraform.tfvars" || { echo "terraform.tfvars : il manque my_ip = \"votre IP\", sans /32."; exit 1; }
echo "Les deux variables sont déclarées, vos valeurs sont dans terraform.tfvars."
```

## 04.2 - Ouvrir SSH à votre seule IP

<!-- goal: configure, secure -->

> ℹ️ **Rappel : le security group et le CIDR.** Sur AWS, le pare-feu d'une machine est un **security group** : des règles d'entrée (`ingress`) et de sortie (`egress`) ; tout ce qu'aucune règle n'autorise est refusé.
>
> Une règle reçoit un port de début et de fin, un protocole, et des adresses en notation **CIDR** : `203.0.113.10/32` désigne une seule adresse, le `/32` disant que ses 32 bits sont fixés ; `0.0.0.0/0` désigne Internet entier.

Le chemin d'une connexion SSH, une fois la machine créée :

```mermaid
flowchart LR
  poste["Votre poste<br/>votre IP"] -- "ssh, port 22" --> sg
  autre["Un autre poste"] -. "ignoré" .-> sg
  subgraph aws["Région eu-west-3, VPC par défaut"]
    sg["Security group<br/>port 22 ouvert à votre IP/32"] --> vm["Instance t3.micro<br/>IP publique"]
  end
```

Vous ne déclarez ni réseau ni sous-réseau : chaque région d'un compte a un **VPC par défaut**, un réseau privé déjà prêt. AWS y place la machine et lui donne une IP publique.

🚧 **À compléter** : ajoutez ce bloc à la fin de `~/byte-layers/terraform/aws-ec2/main.tf`, sous les deux sources de données, et remplacez chaque `____`.

```hcl
resource "aws_security_group" "ssh" {
  name        = "${var.learner}-ssh"
  description = "SSH depuis une seule IP"
  ingress {
    description = "SSH"
    from_port   = ____ # le port de SSH
    to_port     = ____ # le même : une plage d'un seul port
    protocol    = "____" # le protocole de transport de SSH
    cidr_blocks = ["____"] # var.my_ip interpolée, suivie de /32
  }
  tags = {
    Owner = var.learner
  }
}
```

📖 [Provider AWS : aws_security_group, ingress](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/security_group#ingress) · [Terraform : l'interpolation de chaînes](https://developer.hashicorp.com/terraform/language/expressions/strings#interpolation)

```hint
`from_port = 22`, `to_port = 22`, `protocol = "tcp"`, `cidr_blocks = ["${var.my_ip}/32"]` : comme le nom du security group, `${…}` insère la valeur d'une variable dans une chaîne.
```

````solution
`main.tf`, le bloc ajouté :

```hcl
resource "aws_security_group" "ssh" {
  name        = "${var.learner}-ssh"
  description = "SSH depuis une seule IP"
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }
  tags = {
    Owner = var.learner
  }
}
```
````

Ce security group n'a aucune règle `egress` : Terraform retire celle qu'AWS met par défaut. La machine répondra à vos connexions SSH, mais ne pourra rien télécharger sur Internet. Ce lab n'en a pas besoin.

```verify
D=~/byte-layers/terraform/aws-ec2
grep -q '____' "$D/main.tf" && { echo "main.tf : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq 'resource *"aws_security_group" *"ssh"' "$D/main.tf" || { echo "main.tf : il manque resource \"aws_security_group\" \"ssh\"."; exit 1; }
grep -Eq 'from_port *= *22' "$D/main.tf" && grep -Eq 'to_port *= *22' "$D/main.tf" || { echo "main.tf : la règle ingress doit ouvrir le port 22 (from_port et to_port)."; exit 1; }
grep -Eq 'protocol *= *"tcp"' "$D/main.tf" || { echo "main.tf : protocol doit valoir \"tcp\"."; exit 1; }
grep -E 'cidr_blocks' "$D/main.tf" | grep -q '"${var.my_ip}/32"' || { echo "main.tf : cidr_blocks doit valoir [\"\${var.my_ip}/32\"]."; exit 1; }
echo "Le security group n'ouvre SSH qu'à votre IP."
```

## 04.3 - Décrire la machine

<!-- goal: configure -->

La machine est une ressource **`aws_instance`**. Chacun de ses arguments reprend quelque chose que vous avez déjà : l'image et le type de l'étape 03, votre nom, le security group de 04.2.

La source de données des types gratuits rend une **liste**, et une machine n'a qu'un type : il faut en prendre un, le même à chaque plan tant que la liste ne change pas. `sort` range la liste par ordre alphabétique, et `[0]` prend le premier élément : `t3.micro` avant `t8i.micro`. Sans `sort`, le choix suivrait l'ordre de la réponse d'AWS, qui n'est pas garanti.

🚧 **À compléter** : ajoutez ce bloc à la fin de `~/byte-layers/terraform/aws-ec2/main.tf`, et remplacez chaque `____`.

```hcl
resource "aws_instance" "web" {
  ami                    = ____ # l'attribut id de la source data.aws_ami.al2023
  instance_type          = sort(____)[0] # la liste instance_types de la source free
  key_name               = ____ # la variable de votre nom : la paire porte ce nom
  vpc_security_group_ids = [____] # l'attribut id du security group de 04.2
  tags = {
    Name  = "${var.learner}-lab"
    Owner = var.learner
  }
}
```

📖 [Provider AWS : aws_instance](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/instance#argument-reference) · [Terraform : sort](https://developer.hashicorp.com/terraform/language/functions/sort) · [Terraform : les références](https://developer.hashicorp.com/terraform/language/expressions/references)

```hint
`ami = data.aws_ami.al2023.id`, `instance_type = sort(data.aws_ec2_instance_types.free.instance_types)[0]`, `key_name = var.learner`, `vpc_security_group_ids = [aws_security_group.ssh.id]`.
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
  name        = "${var.learner}-ssh"
  description = "SSH depuis une seule IP"
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }
  tags = {
    Owner = var.learner
  }
}

resource "aws_instance" "web" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = sort(data.aws_ec2_instance_types.free.instance_types)[0]
  key_name               = var.learner
  vpc_security_group_ids = [aws_security_group.ssh.id]
  tags = {
    Name  = "${var.learner}-lab"
    Owner = var.learner
  }
}
```
````

```verify
D=~/byte-layers/terraform/aws-ec2
TF=$(command -v terraform || command -v tofu)
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
grep -q '____' main.tf && { echo "main.tf : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq 'resource *"aws_instance" *"web"' main.tf || { echo "main.tf : il manque resource \"aws_instance\" \"web\"."; exit 1; }
grep -Eq 'ami *= *data\.aws_ami\.al2023\.id' main.tf || { echo "main.tf : ami doit valoir data.aws_ami.al2023.id."; exit 1; }
grep -Eq 'instance_type *= *sort\( *data\.aws_ec2_instance_types\.free\.instance_types *\)\[0\]' main.tf || { echo "main.tf : instance_type doit prendre sort(…)[0] sur la liste des types gratuits."; exit 1; }
grep -Eq 'key_name *= *var\.learner' main.tf || { echo "main.tf : key_name doit valoir var.learner."; exit 1; }
grep -Eq 'vpc_security_group_ids *= *\[ *aws_security_group\.ssh\.id *\]' main.tf || { echo "main.tf : vpc_security_group_ids doit citer aws_security_group.ssh.id."; exit 1; }
"$TF" validate -no-color >/dev/null 2>&1 || { echo "terraform validate refuse la configuration : lancez-le pour lire l'erreur."; exit 1; }
echo "La machine est décrite."
```

## 04.4 - Exposer l'IP et la commande SSH, puis appliquer

<!-- goal: configure, run, observe -->

Pour vous connecter, il vous faudra l'IP publique de la machine, connue seulement après sa création. Cette partie est **moins guidée** : les commentaires disent quoi mettre ; à vous de trouver l'attribut, dans la référence liée plus bas.

🚧 **À compléter** : ajoutez ces trois outputs à la fin de `~/byte-layers/terraform/aws-ec2/outputs.tf`, et remplacez chaque `____`.

```hcl
output "instance_type" {
  value = aws_instance.web.instance_type
}

output "public_ip" {
  value = ____ # l'IP publique de l'instance
}

output "ssh_command" {
  value = "____" # ssh -i, votre .pem, ec2-user@, l'IP publique
}
```

📖 [Provider AWS : aws_instance, Attribute Reference](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/instance#attribute-reference)

```hint
`value = aws_instance.web.public_ip`, puis `value = "ssh -i ~/.ssh/${var.learner}.pem ec2-user@${aws_instance.web.public_ip}"`. `ec2-user` est l'utilisateur des images Amazon Linux.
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
  value = "ssh -i ~/.ssh/${var.learner}.pem ec2-user@${aws_instance.web.public_ip}"
}
```
````

Lisez le plan avant d'appliquer : c'est lui qui dit ce qui sera créé, et donc payé.

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform plan
```

Le plan annonce deux créations. Le type est déjà affiché : il vient d'une source de données, que Terraform lit pendant le plan. L'IP publique, elle, ne sera connue qu'après l'apply :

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
ssh_command = "ssh -i ~/.ssh/alice.pem ec2-user@15.188.48.175"
```

Dans la console, **EC2**, puis **Instances**, région de Paris : la machine `<votre nom>-lab` est là, à l'état **Running**.

![La liste Instances d'EC2 : la machine bl-replay-tf-lab en Running, son IP publique dans le détail](assets/ec2-04-instance.png)

Si l'apply échoue sur `InvalidKeyPair.NotFound`, aucune paire ne porte la valeur de `learner` dans la région de Paris : comparez avec **EC2**, **Key Pairs**. S'il échoue sur `No subnets found for the default VPC`, le VPC par défaut du compte a perdu ses sous-réseaux : dans la console, **VPC**, puis **Subnets**, **Actions**, **Create default subnet**, pour une zone de Paris, puis relancez l'apply.

```verify
D=~/byte-layers/terraform/aws-ec2
TF=$(command -v terraform || command -v tofu)
[ -n "$TF" ] || { echo "Ni terraform ni tofu ne répondent."; exit 1; }
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
grep -q '____' outputs.tf && { echo "outputs.tf : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq 'cidr_blocks *= *\[ *"0\.0\.0\.0/0"' main.tf && { echo "main.tf : 0.0.0.0/0 ouvre SSH au monde entier ; n'autorisez que votre IP."; exit 1; }
L=$("$TF" state list 2>/dev/null)
echo "$L" | grep -qx 'aws_security_group.ssh' || { echo "Le state ne contient pas aws_security_group.ssh : lancez terraform apply et répondez yes."; exit 1; }
echo "$L" | grep -qx 'aws_instance.web' || { echo "Le state ne contient pas aws_instance.web : terraform apply est-il allé au bout ?"; exit 1; }
"$TF" output -raw public_ip 2>/dev/null | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$' || { echo "L'output public_ip ne donne pas d'adresse : relisez outputs.tf, puis relancez terraform apply."; exit 1; }
"$TF" output -raw ssh_command 2>/dev/null | grep -Eq '^ssh -i ~/\.ssh/[a-z0-9._-]+\.pem ec2-user@[0-9.]+$' || { echo "L'output ssh_command ne donne pas « ssh -i ~/.ssh/<nom>.pem ec2-user@<ip> » : relisez outputs.tf, puis relancez terraform apply."; exit 1; }
echo "La machine $("$TF" output -raw instance_type) tourne, IP publique $("$TF" output -raw public_ip)."
```
