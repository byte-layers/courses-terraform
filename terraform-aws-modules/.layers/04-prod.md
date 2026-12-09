---
title: "04 - Ajouter prod, puis tout détruire"
description: "Créer l'environnement prod à partir de dev avec d'autres valeurs, constater que chaque environnement a son state, détruire dev sans toucher à prod, puis détruire prod."
---

## 04.1 - Créer prod avec d'autres valeurs

> ℹ️ Un second environnement ne demande pas de nouveau code : le même module, d'autres valeurs. Cette étape est un **objectif**, avec une **expérience** en 04.2. Elle est **moins guidée** : vous avez écrit dev, prod en est la copie.

<!-- goal: configure, run -->

Copiez les fichiers de dev dans prod, sauf `dev.tfvars` et les fichiers de Terraform (`.terraform/`, le state) :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments && cp dev/providers.tf dev/variables.tf dev/main.tf dev/outputs.tf dev/terraform.tfvars prod/
```

Les types gratuits de taille `small`, `t3.small` par exemple, n'existent que sur les comptes créés depuis le 15 juillet 2025. Comment savoir ? Par la date de création du compte, ou, si vous avez fait le lab EC2 (étape 03) : l'output `free_types` listait `t8i.micro` : `small` existe. Il listait `t2.micro` : c'est un compte plus ancien, la liste serait vide et le plan échouerait, gardez `micro`. Sur un compte de formation, demandez au formateur.

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-gitops/environments/prod/prod.tfvars` avec ce contenu, et remplacez chaque `____`.

```hcl
environment = "____" # le nom de cet environnement
size        = "____" # la taille au-dessus de micro
```

````solution
`environments/prod/prod.tfvars` :

```hcl
environment = "prod"
size        = "small"
```
````

Initialisez prod : son dossier n'a encore ni provider ni module préparés.

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/prod && terraform init
```

Puis appliquez-le avec ses valeurs, et répondez `yes` :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/prod && terraform apply -var-file=prod.tfvars
```

Le plan annonce **deux créations**, pas un changement de la machine de dev : prod ne voit que son propre state, vide.

```text
Plan: 2 to add, 0 to change, 0 to destroy.
...
instance_type = "t3.small"
```

![La liste Instances d'EC2 : bl-replay-tf-dev en t3.micro et bl-replay-tf-prod en t3.small, toutes deux Running](assets/mod-04-instances.png)

```verify
D=~/byte-layers/terraform/aws-gitops/environments/prod
TF=$(command -v terraform || command -v tofu)
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
grep -q '____' prod.tfvars 2>/dev/null && { echo "environments/prod/prod.tfvars : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq '^ *environment *= *"prod"' prod.tfvars || { echo "environments/prod/prod.tfvars : environment doit valoir \"prod\"."; exit 1; }
"$TF" state list 2>/dev/null | grep -qx 'module.ec2.aws_instance.web' || { echo "Le state de prod ne contient pas module.ec2.aws_instance.web : lancez terraform apply -var-file=prod.tfvars."; exit 1; }
"$TF" output -raw ssh_command 2>/dev/null | grep -q 'ec2-user@' || { echo "L'output ssh_command de prod est vide : relancez terraform apply -var-file=prod.tfvars."; exit 1; }
echo "La machine de prod tourne, à côté de celle de dev."
```

## 04.2 - Détruire dev sans toucher à prod

<!-- goal: run, observe -->

🧪 **Expérience.** Deux machines tournent, créées par le même module. Que détruit un `terraform destroy` lancé dans `dev` ? Prédisez, puis lancez-le ; lisez le plan avant de répondre `yes` :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform destroy -var-file=dev.tfvars
```

Le plan annonce ce que Terraform va détruire :

```text
  # module.ec2.aws_instance.web will be destroyed
...
Plan: 0 to add, 0 to change, 2 to destroy.
```

Deux destructions : celles du state de dev. La machine de prod n'y figure pas, et Terraform n'y touche pas. Vérifiez-le depuis prod, qui la voit toujours :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/prod && terraform state list
```

Le state de prod contient toujours sa machine :

```text
module.ec2.data.aws_ami.al2023
module.ec2.data.aws_ec2_instance_types.free
module.ec2.aws_instance.web
module.ec2.aws_security_group.ssh
```

Chaque dossier a son fichier `terraform.tfstate` : c'est ce qui sépare les environnements. C'est aussi leur faiblesse : ces deux fichiers vivent sur votre poste seul. Le lab suivant les range dans GitLab.

```verify
TF=$(command -v terraform || command -v tofu)
B=~/byte-layers/terraform/aws-gitops/environments
(cd "$B/dev" && "$TF" state list 2>/dev/null | grep -q '^module.ec2.aws_') && { echo "Le state de dev contient encore des ressources : lancez terraform destroy -var-file=dev.tfvars dans dev."; exit 1; }
(cd "$B/prod" && "$TF" state list 2>/dev/null | grep -qx 'module.ec2.aws_instance.web') || { echo "La machine de prod n'est plus dans son state : avez-vous détruit prod aussi ? Relancez terraform apply -var-file=prod.tfvars dans prod."; exit 1; }
echo "Dev est détruit, prod tourne toujours."
```

## 04.3 - Détruire prod

<!-- goal: run -->

Détruisez prod, la dernière machine du lab, avec ses valeurs, et répondez `yes` :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/prod && terraform destroy -var-file=prod.tfvars
```

`Destroy complete! Resources: 2 destroyed.` Dans la console, **EC2**, **Instances** : vos deux machines sont **Terminated**.

```verify
TF=$(command -v terraform || command -v tofu)
B=~/byte-layers/terraform/aws-gitops/environments
for e in dev prod; do (cd "$B/$e" && "$TF" state list 2>/dev/null | grep -q '^module.ec2.aws_') && { echo "Le state de $e contient encore des ressources : lancez terraform destroy -var-file=$e.tfvars dans $e."; exit 1; }; done
echo "Les deux environnements sont détruits."
```

## Récap

- Le code de la machine vit dans **`modules/ec2`** : il ne connaît ni l'environnement, ni votre nom, ni votre IP ; tout lui arrive par ses **variables**, et il rend l'IP et la commande SSH par ses **outputs**.
- Chaque environnement, **`environments/dev`** et **`environments/prod`**, est un module racine : un bloc **`module`** avec sa `source`, et ses valeurs dans **`<env>.tfvars`**, passé par **`-var-file`**.
- Les ressources s'adressent par **`module.ec2.<ressource>`**, et un output du module se lit par **`module.ec2.<output>`**.
- **Un state par environnement** : un `destroy` dans dev ne touche pas prod. Mais ces states vivent sur votre poste seul.

Le lab [Ranger le state dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-backend) met ce projet dans GitLab, et ses deux states avec.

📖 [Terraform : les modules](https://developer.hashicorp.com/terraform/language/modules)
