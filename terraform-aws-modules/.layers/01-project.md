---
title: "01 - Créer l'arborescence du projet"
description: "Vérifier que la machine du lab EC2 est détruite, puis créer les dossiers modules/ec2, environments/dev et environments/prod."
---

## 01.1 - Créer les dossiers du projet

> ℹ️ Le projet a deux dossiers : `modules/`, le code réutilisable, et `environments/`, un dossier par environnement. Cette étape est un **support**.

```hint
Vous partez de zéro, sans avoir fait le lab EC2 ? Il vous faut deux choses de son étape 01 : votre clé d'accès AWS dans `~/.aws/credentials`, et votre clé privée SSH dans `~/.ssh/<votre nom>.pem`, la paire de clés portant votre nom dans la région de Paris. Le code de la machine, lui, est fourni à l'étape 02, avec quelques valeurs à remplir.
```

Si la machine du lab EC2 tourne encore, elle s'ajoutera aux deux machines de ce lab et consommera des heures pour rien. Si le dossier `~/byte-layers/terraform/aws-ec2` existe, vérifiez que son state est vide :

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform state list
```

Aucune ligne : tout est détruit. Une ligne `aws_instance.web` : lancez `terraform destroy` dans ce dossier avant de continuer.

Créez les trois dossiers du projet :

```exec
mkdir -p ~/byte-layers/terraform/aws-gitops/modules/ec2 ~/byte-layers/terraform/aws-gitops/environments/dev ~/byte-layers/terraform/aws-gitops/environments/prod
```

À la fin du lab, le projet aura cette forme :

```text
aws-gitops/
├── modules/
│   └── ec2/          main.tf  variables.tf  outputs.tf
└── environments/
    ├── dev/          providers.tf  main.tf  variables.tf  outputs.tf  dev.tfvars  terraform.tfvars
    └── prod/         providers.tf  main.tf  variables.tf  outputs.tf  prod.tfvars  terraform.tfvars
```


📖 [Terraform : la structure d'un module](https://developer.hashicorp.com/terraform/language/modules/develop/structure)

```verify
B=~/byte-layers/terraform/aws-gitops
for d in modules/ec2 environments/dev environments/prod; do [ -d "$B/$d" ] || { echo "Pas de dossier $B/$d."; exit 1; }; done
if [ -d ~/byte-layers/terraform/aws-ec2/.terraform ]; then
  TF=$(command -v terraform || command -v tofu)
  (cd ~/byte-layers/terraform/aws-ec2 && "$TF" state list 2>/dev/null | grep -q '^aws_instance') && { echo "La machine du lab EC2 existe encore : lancez terraform destroy dans ~/byte-layers/terraform/aws-ec2."; exit 1; }
fi
echo "Les dossiers du projet sont prêts."
```
