---
title: "02 - Donner à Terraform un accès au projet"
description: "Relever le numéro de votre projet GitLab, créer un jeton d'accès personnel de portée api, puis le passer à Terraform par TF_HTTP_USERNAME et TF_HTTP_PASSWORD, sans l'écrire dans aucun fichier."
---

## 02.1 - Relever le numéro du projet

> ℹ️ Terraform va lire et écrire les states par l'API de GitLab : il lui faut le numéro du projet et un jeton. Cette étape est un **support** : elle se passe surtout dans l'interface de GitLab, et n'a qu'une vérification automatique : qu'aucun jeton n'est écrit dans vos fichiers.

Chaque projet GitLab a un numéro, son **Project ID**. Sur la page de votre projet GitLab, le menu **⋮** en haut à droite propose **Copy project ID**. Notez ce numéro : l'adresse du backend le contient.

![La page du projet GitLab, le menu ⋮ ouvert sur Copy project ID](assets/gb-02-project-id.png)

Pour écrire ou verrouiller un state, GitLab demande au moins le rôle **Maintainer**. Vous êtes **Owner** de votre projet, un rôle au-dessus : c'est bon. Un collègue qui doit appliquer devra être au moins Maintainer : `terraform plan` pose lui aussi le verrou, et un Developer ne lit le state qu'avec `-lock=false`.

📖 [GitLab : les rôles et les states Terraform](https://docs.gitlab.com/user/infrastructure/iac/terraform_state/)

## 02.2 - Créer un jeton d'accès personnel

Un **jeton d'accès personnel** remplace votre mot de passe pour un programme, avec une portée choisie et une date de fin. Dans GitLab : votre avatar, **Edit profile**, puis, dans le menu de gauche, **Access** et **Personal access tokens**, et **Generate token**, **Legacy token**. Sur une version plus ancienne de GitLab, le bouton s'appelle **Add new token**.

| Champ | Valeur |
|---|---|
| **Token name** | `terraform-aws-gitops` |
| **Expiration date** | la fin de votre formation : un jeton de lab n'a pas à vivre plus longtemps |
| **Scopes** | `api` |

![Le formulaire Generate legacy token : le nom terraform-aws-gitops, une date de fin, le scope api coché](assets/gb-02-token-form.png)

**Generate token**, en bas du formulaire, affiche le jeton, qui commence par `glpat-`. Copiez-le : GitLab ne le montrera plus.

![La page Your new token has been created : le jeton masqué et son bouton de copie](assets/gb-02-token-created.png)

Ce chemin a été relevé sur GitLab 19.6 ; d'une version à l'autre, le nom d'un bouton peut changer.

> ⚠️ **Ce que ce jeton permet.** Un jeton de portée `api` agit avec tous vos droits, sur tous vos projets : rangez-le comme un mot de passe. Un jeton de projet (**Settings**, **Access tokens** du projet), limité à ce seul projet, ferait aussi l'affaire. À la fin du parcours, révoquez-le : **Personal access tokens**, **⋮**, **Revoke**.

📖 [GitLab : les jetons d'accès personnels](https://docs.gitlab.com/user/profile/personal_access_tokens/)

## 02.3 - Passer le jeton par l'environnement

Le backend `http` de Terraform lit son identifiant dans la variable d'environnement **`TF_HTTP_USERNAME`** et son mot de passe dans **`TF_HTTP_PASSWORD`**. Le jeton ira là, et nulle part ailleurs : ni dans un fichier du projet, ni dans une option `-backend-config=password=…`, que Terraform recopierait dans `.terraform/`.

Exportez votre identifiant GitLab, celui qui apparaît dans l'adresse de votre profil, en remplaçant `alice` :

```exec
export TF_HTTP_USERNAME=alice
```

Le jeton, lu au clavier sans être affiché ni écrit dans l'historique du shell :

```exec
read -rs TF_HTTP_PASSWORD && export TF_HTTP_PASSWORD
```

🔍 **Comprendre la commande**

| Morceau | Rôle |
|---|---|
| `read TF_HTTP_PASSWORD` | lit une ligne au clavier et la range dans la variable `TF_HTTP_PASSWORD` |
| `-r` | garde les `\` tels quels |
| `-s` | n'affiche pas ce que vous tapez |
| `export TF_HTTP_PASSWORD` | rend la variable visible des programmes lancés depuis ce terminal, dont Terraform |

Collez le jeton, puis **Entrée** : rien ne s'affiche, c'est voulu. Ces deux variables vivent dans ce terminal seulement ; un nouveau terminal demande de refaire ces deux commandes.

> ⚖️ **Remarque.** Dans le pipeline du lab suivant, ce sont les mêmes variables, avec d'autres valeurs : l'identifiant `gitlab-ci-token` et le jeton du job, que GitLab crée à chaque job. Les fichiers du projet, eux, ne changent pas.

```verify
D=~/byte-layers/terraform/aws-gitops
grep -rqs 'glpat-' "$D" --include='*.tf' --include='*.hcl' --include='*.tfvars' && { echo "Un jeton GitLab (glpat-…) est écrit dans un fichier de $D : retirez-le, et révoquez ce jeton."; exit 1; }
echo "Contrôle de sécurité : aucun jeton dans les fichiers du projet. Gardez ce terminal ouvert : les deux variables n'existent que dans celui-ci."
```
