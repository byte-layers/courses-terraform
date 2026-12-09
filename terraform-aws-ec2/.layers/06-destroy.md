---
title: "06 - Tout détruire"
description: "Détruire la machine et le security group avec terraform destroy, vérifier dans la console qu'il ne reste rien qui tourne, puis récapituler."
---

## 06.1 - Détruire la machine, puis vérifier

> ⚠️ Une machine EC2 compte ses heures tant qu'elle tourne, et son IP publique aussi : dans l'offre gratuite, elles consomment votre quota ou vos crédits ; hors offre, elles sont facturées. Cette étape est un **objectif** : ne la sautez pas.

<!-- goal: run, observe -->

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform destroy
```

Le plan liste les deux ressources, `Plan: 0 to add, 0 to change, 2 to destroy.` Répondez `yes`. Terraform défait dans l'ordre inverse de la création : la machine d'abord, puis le security group qu'elle utilisait. Arrêter une machine EC2 prend une trentaine de secondes :

```text
aws_instance.web: Destroying... [id=i-0224a5a6585dd5454]
aws_instance.web: Still destroying... [00m10s elapsed]
...
aws_instance.web: Destruction complete after 30s
aws_security_group.ssh: Destroying... [id=sg-0bccf9b4f02baca5e]
aws_security_group.ssh: Destruction complete after 0s

Destroy complete! Resources: 2 destroyed.
```

Dans la console, **EC2**, puis **Instances** : `<votre nom>-lab` est à l'état **Terminated**, et disparaît de la liste au bout d'une heure environ. Une machine terminée ne coûte plus rien.

> ⚖️ **Ce qui reste après destroy.** Ce qui reste ne coûte rien : la paire de clés, votre utilisateur et, sur votre compte, l'alerte de budget. La clé d'accès, elle, ouvre le compte à qui la trouve : sur votre compte, si vous n'en avez plus l'usage, désactivez-la : **IAM**, **Users**, votre utilisateur, onglet **Security credentials**, **Actions**, **Deactivate** ; sur un compte de formation, le formateur supprime les utilisateurs en fin de session.

```verify
D=~/byte-layers/terraform/aws-ec2
TF=$(command -v terraform || command -v tofu)
[ -n "$TF" ] || { echo "Ni terraform ni tofu ne répondent."; exit 1; }
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
[ -f terraform.tfstate ] || { echo "Pas de terraform.tfstate dans $D."; exit 1; }
"$TF" state list 2>/dev/null | grep -q '^aws_' && { echo "Le state contient encore des ressources : lancez terraform destroy et répondez yes."; exit 1; }
echo "La machine et le security group sont détruits."
```

## Récap

- Le provider **`hashicorp/aws`** se règle dans un bloc `provider "aws"` : la **région** (`eu-west-3` pour Paris) ; les clés d'accès restent hors du code, dans `~/.aws/credentials`, pour un utilisateur IAM à votre nom.
- Un bloc **`data`** lit une information chez le fournisseur sans rien créer : `aws_ec2_instance_types` filtrée sur `free-tier-eligible` donne les types gratuits du compte, `aws_ami` la dernière image Amazon Linux 2023.
- Un **security group** est le pare-feu de la machine : le port 22 ouvert à votre seule IP, en `/32`. Changer une règle le modifie sur place, sans toucher à la machine.
- **`aws_instance`** assemble l'image, le type, la paire de clés et le security group ; AWS la place dans le VPC par défaut avec une IP publique. Votre nom, en variable, sépare vos ressources de celles des autres sur un compte partagé.
- On entre avec `ssh -i <clé.pem> ec2-user@<ip>`, et `terraform destroy` arrête de payer.

Le bit [Le state partagé : les backends distants de Terraform](https://byte-layers.com/fr/bits/terraform-remote-backend) présente `s3`, le backend des équipes qui travaillent sur AWS.

Vos fichiers restent dans `~/byte-layers/terraform/aws-ec2`. Pour les supprimer : `rm -rf ~/byte-layers/terraform/aws-ec2`.
