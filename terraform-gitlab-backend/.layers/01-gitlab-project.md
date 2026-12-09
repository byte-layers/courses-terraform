---
title: "01 - Mettre le projet dans GitLab"
description: "Écrire le .gitignore qui garde hors de Git les states, les valeurs personnelles et les dossiers de Terraform, puis pousser le projet dans votre projet GitLab, neuf ou existant."
---

## 01.1 - Garder states et valeurs personnelles hors de Git

> ℹ️ Le code du projet va dans un dépôt Git, sur GitLab. Ses states, ses valeurs personnelles et ses clés, eux, n'y vont jamais. Cette étape est un **support**.

Un state contient les attributs de chaque ressource, parfois des secrets en clair ; `terraform.tfvars` contient votre nom et votre IP ; `.terraform/` contient les providers téléchargés, des centaines de mégaoctets. Le fichier `.gitignore` liste ce que Git doit ignorer.

Créez `~/byte-layers/terraform/aws-gitops/.gitignore` avec ce contenu, donné tel quel :

```text
# Dossiers et states de Terraform : jamais dans Git
.terraform/
*.tfstate
*.tfstate.*
tfplan
# Valeurs personnelles : votre nom, votre IP
terraform.tfvars
# Clés
*.pem
```

Un fichier de Terraform, lui, **doit** aller dans Git : `.terraform.lock.hcl`, créé par `init` dans chaque environnement. Il fige les versions exactes des providers, pour que le pipeline du lab suivant télécharge les mêmes que vous.

📖 [Git : gitignore](https://git-scm.com/docs/gitignore) · [Terraform : le fichier de verrouillage des dépendances](https://developer.hashicorp.com/terraform/language/files/dependency-lock)

```verify
G=~/byte-layers/terraform/aws-gitops/.gitignore
[ -f "$G" ] || { echo "Pas de $G."; exit 1; }
for p in '.terraform/' '*.tfstate' '*.tfstate.*' 'terraform.tfvars' '*.pem'; do grep -qxF "$p" "$G" || { echo ".gitignore : il manque la ligne $p."; exit 1; }; done
grep -q 'lock.hcl' "$G" && { echo ".gitignore : .terraform.lock.hcl doit rester dans Git, retirez-le."; exit 1; }
echo "Le .gitignore garde states, valeurs personnelles et clés hors de Git."
```

## 01.2 - Pousser le projet dans votre projet GitLab

Il vous faut un projet GitLab : créez-en un vide (**New project**, **Create blank project**, sans fichier README), ou prenez un projet existant qui vous appartient : le projet Terraform s'ajoute à côté de ses fichiers, mais le premier push demandera une étape de plus (voir l'indice après `git push`).

Dans la suite, ce projet est **votre projet GitLab**. Sur sa page, le bouton **Code** donne son adresse de clonage, en HTTPS ou en SSH.

![Un projet GitLab vide, le bouton Code ouvert sur les adresses Clone with SSH et Clone with HTTP](assets/gb-01-empty-code.png)

Faites du dossier un dépôt Git, sur une branche `main` :

```exec
cd ~/byte-layers/terraform/aws-gitops && git init -b main
```

Ajoutez tout ce que `.gitignore` laisse passer :

```exec
cd ~/byte-layers/terraform/aws-gitops && git add .
```

Regardez la liste de ce qui sera enregistré : ni `terraform.tfstate`, ni `terraform.tfvars`, ni `.terraform/`.

```exec
cd ~/byte-layers/terraform/aws-gitops && git status --short
```

La liste commence ainsi : seulement vos fichiers de code, sans state ni `.terraform/` :

```text
A  .gitignore
A  environments/dev/.terraform.lock.hcl
A  environments/dev/dev.tfvars
A  environments/dev/main.tf
...
A  modules/ec2/variables.tf
```

Enregistrez ce premier état du projet dans un commit :

```exec
cd ~/byte-layers/terraform/aws-gitops && git commit -m "Projet Terraform : module ec2, environnements dev et prod"
```

Reliez le dépôt à votre projet GitLab, en remplaçant l'adresse par celle du bouton **Code** :

```exec
cd ~/byte-layers/terraform/aws-gitops && git remote add origin https://gitlab.com/alice/aws-gitops.git
```

Poussez la branche `main` vers votre projet GitLab :

```exec
cd ~/byte-layers/terraform/aws-gitops && git push -u origin main
```

```hint
Le push est refusé (`rejected … fetch first`) ? Votre projet GitLab existait déjà avec des fichiers : récupérez d'abord son historique avec `git pull --rebase origin main --allow-unrelated-histories`, puis relancez le push. Sa branche par défaut s'appelle peut-être `master` : remplacez alors `main` dans les deux commandes.
```

Rechargez la page de votre projet GitLab : les dossiers `modules` et `environments` y sont, sans aucun state.

![La page du projet GitLab après le push : les dossiers environments et modules/ec2, et le fichier .gitignore](assets/gb-01-pushed.png)

📖 [GitLab : créer un projet](https://docs.gitlab.com/user/project/) · [git push](https://git-scm.com/docs/git-push)
