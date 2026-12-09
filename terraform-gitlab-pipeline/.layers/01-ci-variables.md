---
title: "01 - Préparer les variables et les runners du pipeline"
description: "Ranger la clé d'accès AWS, votre nom et votre IP dans les variables CI/CD de votre projet GitLab, puis vérifier qu'un runner prendra les jobs."
---

## 01.1 - Ranger les secrets dans les variables CI/CD

> ℹ️ Le pipeline tourne sur un runner, une machine de GitLab ou la vôtre, pas dans votre terminal : il n'a ni votre `~/.aws/credentials`, ni votre `terraform.tfvars`, que Git ignore. Tout cela passe par des **variables CI/CD**. Cette étape est un **support** : elle se passe dans l'interface de GitLab et n'a pas de vérification automatique : comparez votre écran aux captures.

Dans votre projet GitLab : **Settings**, puis **CI/CD**, section **Variables**, **Add variable**. Créez ces quatre variables :

| Key | Value | Visibility | Pourquoi ce nom |
|---|---|---|---|
| `AWS_ACCESS_KEY_ID` | l'identifiant de votre clé d'accès, `AKIA…` | **Masked** | le provider AWS le lit automatiquement dans l'environnement |
| `AWS_SECRET_ACCESS_KEY` | la clé secrète | **Masked and hidden** | idem |
| `TF_VAR_learner` | le nom de votre paire de clés, la valeur de `learner` dans `terraform.tfvars` | Visible | Terraform donne la valeur de `TF_VAR_<nom>` à la variable `<nom>` |
| `TF_VAR_my_ip` | votre IP, `curl -s https://checkip.amazonaws.com` | Visible | idem : le pare-feu s'ouvrira à votre poste |

**Masked** cache la valeur dans les journaux des jobs ; **Masked and hidden** la cache aussi dans cette page, même pour vous, une fois enregistrée.

Pour chacune, **décochez Protect variable** : une variable protégée n'est donnée qu'aux branches protégées, et la branche `dev` ne l'est pas.

![Settings > CI/CD > Variables : les quatre variables ; les deux clés AWS sont Masked, la secrète aussi Hidden (GitLab CE 19.6.2, valeurs factices)](assets/pl-01-variables.png)

> ⚖️ **Remarque.** En équipe, on protège `dev` et `main`, et on garde les variables protégées : seules ces branches reçoivent les clés. Mieux encore, le pipeline s'authentifie auprès d'AWS par **OIDC**, avec un rôle et des clés temporaires, sans clé permanente à ranger.

📖 [GitLab : les variables CI/CD](https://docs.gitlab.com/ci/variables/) · [Terraform : les variables d'environnement TF_VAR_](https://developer.hashicorp.com/terraform/cli/config/environment-variables#tf_var_name) · [Provider AWS : les variables d'environnement](https://registry.terraform.io/providers/hashicorp/aws/latest/docs#environment-variables)

## 01.2 - Vérifier qu'un runner prendra les jobs

Un job est exécuté par un **runner**. Sur gitlab.com, les **runners partagés** de GitLab (appelés *instance runners* dans l'interface) sont actifs par défaut, selon sa documentation : **Settings**, **CI/CD**, section **Runners**, l'interrupteur **Turn on instance runners for this project** est allumé. Un compte neuf doit parfois valider son identité avant de pouvoir s'en servir ; GitLab le demande au premier pipeline.

![Settings > CI/CD > Runners, onglet Instance : l'interrupteur Turn on instance runners allumé, un runner d'instance en ligne (capture sur une instance GitLab CE 19.6.2 locale ; sur gitlab.com, la liste montre les runners de GitLab)](assets/pl-01-runners.png)

> ℹ️ **Rappel : qui exécute vos jobs.** Un runner partagé est une machine de GitLab, partagée avec d'autres projets : rien à installer, mais des minutes comptées et vos clés AWS qui transitent par une machine qui n'est pas à vous. Pour vos propres projets et vos déploiements, un **runner à vous**, sur une machine que vous gérez, est conseillé. Pour aller plus loin : le bit [Les runners : qui exécute vos pipelines](https://byte-layers.com/fr/bits/gitlab-runner) compare les deux ; [Où installer un runner, quel executor choisir](https://byte-layers.com/fr/bits/runner-executors) et [Régler un runner](https://byte-layers.com/fr/bits/runner-configuration) aident à choisir et à régler ; le lab [Un runner GitLab sur son poste](https://byte-layers.com/fr/labs/gitlab-runner-local) en installe un.

📖 [GitLab : les runners de gitlab.com](https://docs.gitlab.com/ci/runners/)
