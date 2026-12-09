---
title: "05 - Se connecter en SSH"
description: "Se connecter à la machine avec la clé privée de votre paire, lire son système, puis changer l'IP autorisée pour voir le security group couper l'accès, et le rétablir."
---

## 05.1 - Entrer dans la machine en SSH

> ℹ️ La machine tourne, le port 22 est ouvert à votre IP, et AWS a installé votre clé publique sur la machine. 05.1 est un **objectif**, 05.2 une **expérience**.

<!-- goal: connect, observe -->

L'output `ssh_command` de l'étape 04 contient la commande toute prête. Affichez-la ; `-raw` l'écrit sans guillemets :

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform output -raw ssh_command; echo
```

`-raw` n'ajoute pas de retour à la ligne ; le `echo` qui suit en ajoute un, pour que l'invite du terminal ne se colle pas à la commande.

🚧 **À taper** : la commande affichée, dans le terminal. Elle assemble trois morceaux : `-i` désigne la clé privée, `ec2-user` est l'utilisateur des images Amazon Linux, puis vient l'IP publique.

```hint
Copiez la ligne affichée, par exemple `ssh -i ~/.ssh/alice.pem ec2-user@15.188.48.175`, et lancez-la. Si elle affiche autre chose, relisez l'output ssh_command de 04.4.
```

À la première connexion, `ssh` ne connaît pas encore cette machine et demande confirmation :

```text
The authenticity of host '15.188.48.175 (15.188.48.175)' can't be established.
ED25519 key fingerprint is SHA256:…
Are you sure you want to continue connecting (yes/no/[fingerprint])? yes
```

Répondez `yes`. L'invite change : vous êtes **sur la machine**, à Paris.

```text
[ec2-user@ip-172-31-… ~]$
```

Si `ssh` répond `Connection refused`, la machine démarre encore : attendez trente secondes et relancez. S'il répond `UNPROTECTED PRIVATE KEY FILE`, la clé est lisible par d'autres : refaites le `chmod 400` de 01.4. S'il répond `Permission denied (publickey)`, la clé ou l'utilisateur de la commande est faux : relisez l'output `ssh_command` (04.4) et la valeur de `learner`.

Si `ssh` attend puis répond qu'il a dépassé le délai (`Operation timed out`, ou `Connection to … port 22 timed out`), alors que la machine tourne et que `my_ip` est juste, votre réseau bloque sans doute le port 22 en sortie : c'est fréquent sur un réseau d'école ou d'entreprise : l'encadré qui suit `exit` donne une autre entrée.

Regardez où vous êtes :

```exec
grep PRETTY /etc/os-release && df -h /
```

Le système est celui de l'AMI choisie à l'étape 03, et le disque fait 8 Go, la taille de l'image :

```text
PRETTY_NAME="Amazon Linux 2023.12.20261204"
Filesystem      Size  Used Avail Use% Mounted on
/dev/nvme0n1p1  8.0G  1.6G  6.5G  20% /
```

Quittez la machine, pour revenir sur votre poste :

```exec
exit
```

> ℹ️ **SSH bloqué par votre réseau : entrer par la console.** La console d'AWS ouvre un terminal dans votre navigateur, par **EC2 Instance Connect**. La connexion part alors des adresses d'AWS, pas des vôtres : le security group doit d'abord les autoriser. Deux ajouts dans `main.tf`. Cette source de données lit la liste des adresses d'AWS :
>
> ```hcl
> data "aws_ec2_managed_prefix_list" "instance_connect" {
>   name = "com.amazonaws.eu-west-3.ec2-instance-connect"
> }
> ```
>
> Et cette seconde règle, dans le bloc `aws_security_group`, après la première :
>
> ```hcl
>   ingress {
>     description     = "EC2 Instance Connect"
>     from_port       = 22
>     to_port         = 22
>     protocol        = "tcp"
>     prefix_list_ids = [data.aws_ec2_managed_prefix_list.instance_connect.id]
>   }
> ```
>
> Lancez `terraform apply`. Puis, dans la console : **EC2**, **Instances**, cochez votre machine, **Connect**, onglet **In web browser**, option **EC2 Instance Connect**, utilisateur `ec2-user`, **Connect**. Si la console affiche **Unable to verify the host key**, répondez **Yes** : c'est votre machine, créée à l'instant. Il faut aussi le droit `ec2-instance-connect:SendSSHPublicKey` : sur un compte de formation, demandez-le au formateur s'il manque ; sur votre compte, ajoutez la politique **EC2InstanceConnect** à votre utilisateur. Les vérifications de cette étape acceptent cette entrée.

![Le terminal EC2 Instance Connect dans le navigateur : l'invite ec2-user et la sortie de grep et df](assets/ec2-05-instance-connect.png)

📖 [EC2 : se connecter avec un client SSH](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-linux-inst-ssh.html) · [EC2 Instance Connect : les adresses à autoriser](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-connect-prerequisites.html)

```verify
D=~/byte-layers/terraform/aws-ec2
TF=$(command -v terraform || command -v tofu)
[ -n "$TF" ] || { echo "Ni terraform ni tofu ne répondent."; exit 1; }
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
N=$(sed -nE 's/^ *learner *= *"([^"]+)".*/\1/p' terraform.tfvars)
IP=$("$TF" output -raw public_ip 2>/dev/null)
[ -n "$IP" ] || { echo "Pas d'IP publique dans les outputs : avez-vous fait l'étape 04 ?"; exit 1; }
U=$(ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o LogLevel=ERROR -o ConnectTimeout=10 -i ~/.ssh/"$N".pem ec2-user@"$IP" whoami 2>&1)
[ "$U" = "ec2-user" ] && { echo "Connexion SSH à $IP réussie, en ec2-user."; exit 0; }
"$TF" state show aws_security_group.ssh 2>/dev/null | grep -q '"pl-' && { echo "SSH ne passe pas depuis ce poste, mais le security group autorise EC2 Instance Connect : entrez par la console."; exit 0; }
echo "La connexion SSH à $IP échoue : $U"; exit 1
```

## 05.2 - Couper l'accès pour voir le pare-feu agir

<!-- goal: secure, observe -->

🧪 **Expérience.** Que se passe-t-il si votre IP n'est plus celle autorisée ? Simulez-le : appliquez la configuration avec une autre adresse, `203.0.113.7`, réservée à la documentation et utilisée par personne. Une valeur passée par `-var` l'emporte sur `terraform.tfvars` :

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform apply -var my_ip=203.0.113.7
```

Avant de lire le plan, demandez-vous : la machine va-t-elle être recréée ? Le plan répond :

```text
  # aws_security_group.ssh will be updated in-place
  ~ resource "aws_security_group" "ssh" {
...
Plan: 0 to add, 1 to change, 0 to destroy.
```

Seul le security group change, **sur place** (`~`) : la machine n'est pas touchée. Répondez `yes`, puis tentez de vous connecter, avec une attente courte. Remplacez `alice` par votre nom dans la commande :

```exec
cd ~/byte-layers/terraform/aws-ec2 && ssh -o ConnectTimeout=10 -i ~/.ssh/alice.pem ec2-user@$(terraform output -raw public_ip)
```

> 🔍 **Comprendre la commande.** C'est la commande de 05.1, avec deux différences. `-o ConnectTimeout=10` abandonne au bout de 10 secondes, sans attendre le délai du système. `$(terraform output -raw public_ip)` est remplacé par l'IP publique, lue dans le state.

Aucun refus : le security group ignore vos paquets, et `ssh` abandonne au bout de 10 secondes :

```text
Connection to 15.188.48.175 port 22 timed out
```

C'est ce que verra tout autre poste sur Internet. Si vous entrez par la console, l'expérience ne coupe pas votre accès : la règle Instance Connect reste ; lisez seulement le plan. Rétablissez votre accès : sans `-var`, Terraform reprend `terraform.tfvars`, et le plan remet votre IP.

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform apply
```

Répondez `yes`, puis reconnectez-vous avec la commande `ssh_command` de 05.1 : l'accès est revenu.

> ⚖️ **Quand votre IP change.** Si votre fournisseur d'accès change votre IP, vous vivrez cette coupure pour de vrai. Le remède est le même : relire votre IP avec `curl` comme en 04.1, la reporter dans `terraform.tfvars`, puis `terraform apply`. Sur un compte de formation, c'est aussi ce que fait le formateur quand une salle change de réseau.

```verify
D=~/byte-layers/terraform/aws-ec2
TF=$(command -v terraform || command -v tofu)
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
"$TF" state show aws_security_group.ssh 2>/dev/null | grep -q '203.0.113.7' && { echo "Le security group autorise encore 203.0.113.7 : relancez terraform apply, sans -var."; exit 1; }
N=$(sed -nE 's/^ *learner *= *"([^"]+)".*/\1/p' terraform.tfvars)
IP=$("$TF" output -raw public_ip 2>/dev/null)
U=$(ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o LogLevel=ERROR -o ConnectTimeout=10 -i ~/.ssh/"$N".pem ec2-user@"$IP" whoami 2>&1)
[ "$U" = "ec2-user" ] && { echo "Votre IP est de nouveau autorisée."; exit 0; }
MY=$(sed -nE 's/^ *my_ip *= *"([^"]+)".*/\1/p' terraform.tfvars)
"$TF" state show aws_security_group.ssh 2>/dev/null | grep -q "\"$MY/32\"" || { echo "Le security group n'autorise pas $MY : relancez terraform apply, sans -var."; exit 1; }
"$TF" state show aws_security_group.ssh 2>/dev/null | grep -q '"pl-' && { echo "Votre IP est de nouveau dans le security group ; SSH ne passe pas depuis ce poste, EC2 Instance Connect reste votre entrée."; exit 0; }
echo "La connexion SSH à $IP échoue encore : $U"; exit 1
```
