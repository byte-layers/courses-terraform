---
title: "04 - Livrer prod par une merge request"
description: "Fusionner dev dans main par une merge request, lire le plan de prod, l'appliquer puis le détruire par les jobs manuels, et faire le ménage des secrets."
---

## 04.1 - Fusionner dev dans main

> ℹ️ En GitOps, livrer en prod, c'est fusionner dans `main`. Cette étape est un **objectif**, **moins guidée** : les jobs sont les mêmes qu'en dev, seul l'environnement change.

<!-- goal: run -->

Dans votre projet GitLab, **Code**, puis **Merge requests**, **New merge request** : source `dev`, cible `main`. Relisez l'onglet **Changes** : `.gitlab-ci.yml`, et peut-être quelques `.tf` réalignés par `terraform fmt`. Puis **Merge**, en décochant **Delete source branch** : la branche `dev` sert encore.

![La merge request de dev vers main, onglet Changes : le fichier .gitlab-ci.yml ajouté](assets/pl-mr-changes.png)

La fusion crée un commit sur `main`, et ce commit lance un pipeline : la première règle de `workflow:rules` donne `TF_ENV: prod`.

Sur votre poste, ramenez `main` à jour :

```exec
cd ~/byte-layers/terraform/aws-gitops && git switch main && git pull
```

```verify
B=~/byte-layers/terraform/aws-gitops
git -C "$B" cat-file -e origin/main:.gitlab-ci.yml 2>/dev/null || { echo "main n'a pas .gitlab-ci.yml sur GitLab : fusionnez la merge request, puis git pull sur main."; exit 1; }
git -C "$B" cat-file -e main:.gitlab-ci.yml 2>/dev/null || { echo "Votre main local n'a pas .gitlab-ci.yml : git switch main && git pull."; exit 1; }
echo "Le pipeline est sur main."
```

## 04.2 - Appliquer prod, puis le détruire

<!-- goal: observe, run -->

Dans **Build > Pipelines**, ouvrez le pipeline de `main`. Ouvrez le job **plan** et relisez son résumé : deux créations, et un type de la taille de prod, `small`.

```text
      + instance_type = "t3.small"
...
Plan: 2 to add, 0 to change, 0 to destroy.
```

Puis, comme en dev : ▶ sur **apply**, la `ssh_command` du journal sur votre poste, et ▶ sur **destroy**. Dans *Operate > Environments*, l'environnement `prod` est apparu, puis arrêté.

![Le pipeline de main : les quatre jobs réussis, apply et destroy compris](assets/pl-prod-pipeline-done.png)

> ⚖️ **Remarque.** Ici, la même personne pousse, relit et applique. En équipe, `main`, déjà protégée par GitLab contre le push direct, n'accepte en plus que des merge requests **approuvées** (règles d'approbation, **Settings > Merge requests**). On affiche aussi le résumé du plan **dans la merge request**, avant la fusion, pour qu'il soit relu avec le code ; GitLab le fait avec un rapport `terraform` dans les artefacts.

## 04.3 - Faire le ménage

<!-- goal: run -->

Les machines sont détruites ; restent des secrets qui ne servent plus. Dans **Settings > CI/CD > Variables**, supprimez `AWS_ACCESS_KEY_ID` et `AWS_SECRET_ACCESS_KEY`. Dans votre profil, **Edit profile**, **Personal access tokens** : révoquez (**Revoke**) le jeton créé pour le state.

Dans la console AWS, **EC2**, **Instances**, filtrez sur votre nom : aucune machine `Running`. **Security Groups** : aucun groupe `<nom>-dev-ssh` ni `<nom>-prod-ssh`.

## Récap

- **GitOps** : le dépôt décrit l'infrastructure, le **pipeline** l'applique ; une branche par environnement, **`dev`** et **`main`**, et **`workflow:rules`** fixe **`TF_ENV`** selon la branche.
- Les jobs tournent dans l'image **`hashicorp/terraform`**, avec **`entrypoint: [""]`** ; un job caché **`.terraform`** et **`extends`** partagent le `cd` et l'`init`.
- Le state se lit dans GitLab avec **`gitlab-ci-token`** et **`CI_JOB_TOKEN`**, le jeton du job ; les clés d'AWS et vos valeurs viennent des **variables CI/CD** (**Masked**, et **`TF_VAR_<nom>`**).
- **`fmt-validate`** et **`plan`** tournent à chaque push ; le plan est **enregistré** (`-out=tfplan`) et gardé en **artefact**.
- **`apply`** et **`destroy`** sont des jobs **`when: manual`** : on relit le plan, puis on clique ; `apply tfplan` applique exactement le plan relu.
- Livrer en prod, c'est **fusionner dans `main`** par une merge request.

📖 [GitLab : Terraform et GitLab CI](https://docs.gitlab.com/user/infrastructure/iac/) · [GitLab : les environnements](https://docs.gitlab.com/ci/environments/)
