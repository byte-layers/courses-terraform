---
title: "03 - Livrer dev par la branche dev"
description: "Pousser le pipeline sur la branche dev, lire le plan dans le journal du job, appliquer ce plan par le job manuel, se connecter à la machine, puis la détruire par le job destroy."
---

## 03.1 - Pousser le pipeline sur la branche dev

> ℹ️ Le pipeline est écrit ; il tourne dès qu'il arrive sur une branche que `workflow:rules` connaît. Cette étape est un **objectif** : vous livrez dev sans lancer Terraform sur votre poste. Elle se passe surtout dans votre projet GitLab, et se constate par des captures.

<!-- goal: run -->

Créez la branche `dev` à partir de `main`, et placez-vous dessus :

```exec
cd ~/byte-layers/terraform/aws-gitops && git switch -c dev
```

Enregistrez le pipeline, et les fichiers que `terraform fmt` a peut-être réalignés :

```exec
cd ~/byte-layers/terraform/aws-gitops && git add .gitlab-ci.yml environments modules && git commit -m "Pipeline : plan à chaque push, apply et destroy manuels"
```

Poussez la branche ; `-u` relie la branche locale à celle de GitLab, pour les `git push` suivants :

```exec
cd ~/byte-layers/terraform/aws-gitops && git push -u origin dev
```

Dans votre projet GitLab, **Build**, puis **Pipelines** : un pipeline vient de démarrer sur `dev`, avec ses quatre stages. `fmt-validate` puis `plan` tournent seuls ; `apply` et `destroy` attendent, avec un bouton ▶.

![Le pipeline de dev sur GitLab CE 19.6.2 : fmt-validate et plan réussis, apply en attente avec son bouton ▶ ; destroy, à droite, attend aussi](assets/pl-dev-pipeline-waiting.png)

> ⚠️ **`fmt-validate` échoue.** Son journal liste les fichiers mal mis en forme : lancez `terraform fmt -recursive` à la racine du projet, enregistrez, poussez. Un pipeline qui ne démarre pas du tout vient souvent d'une erreur dans `.gitlab-ci.yml` : **Build > Pipeline editor** la montre, ligne à ligne.

```verify
B=~/byte-layers/terraform/aws-gitops
[ "$(git -C "$B" branch --show-current)" = "dev" ] || { echo "Vous n'êtes pas sur la branche dev : git switch dev."; exit 1; }
git -C "$B" ls-files | grep -qx '.gitlab-ci.yml' || { echo ".gitlab-ci.yml n'est pas enregistré dans Git : git add .gitlab-ci.yml, git commit."; exit 1; }
git -C "$B" rev-parse -q --verify origin/dev >/dev/null || { echo "La branche dev n'est pas sur GitLab : git push -u origin dev."; exit 1; }
[ -z "$(git -C "$B" log origin/dev..dev --oneline)" ] || { echo "Des commits de dev ne sont pas poussés : git push."; exit 1; }
echo "Le pipeline est sur la branche dev, dans GitLab."
```

## 03.2 - Lire le plan dans le journal du job

<!-- goal: observe -->

Cliquez sur le job **plan** : son journal est la sortie de `terraform plan`, celle de votre poste, en plus courte : `TF_IN_AUTOMATION` retire les conseils destinés à un humain. Il commence par l'`init`, qui lit le state `dev` dans GitLab, vide depuis le lab précédent :

```text
$ cd environments/$TF_ENV
$ terraform init -backend-config=backend.hcl
Initializing the backend...
Successfully configured the backend "http"!
```

Puis le plan, et l'envoi du fichier où il est enregistré :

```text
  # module.ec2.aws_instance.web will be created
  # module.ec2.aws_security_group.ssh will be created
Plan: 2 to add, 0 to change, 0 to destroy.
...
Uploading artifacts...
environments/dev/tfplan: found 1 matching artifact files and directories
```

C'est ce qu'il faut relire avant de cliquer : **2 to add**, rien à changer, **rien à détruire**. Sur un vrai projet, un `destroy` inattendu dans ce résumé arrête tout. En haut à droite du journal, **Job artifacts** montre `tfplan`, gardé un jour.

![Le journal du job plan : le détail des ressources, puis Plan: 2 to add, 0 to change, 0 to destroy, et l'artefact tfplan envoyé](assets/pl-dev-plan-log.png)

> ⚠️ **`Error: No valid credential sources found`** : les variables `AWS_ACCESS_KEY_ID` et `AWS_SECRET_ACCESS_KEY` manquent au job, ou sont protégées alors que `dev` ne l'est pas. **`No value for required variable "learner"`** : même chose pour `TF_VAR_learner`. Revoyez 01.1, puis **Retry** sur le job.

## 03.3 - Appliquer le plan relu, puis se connecter

<!-- goal: run, observe -->

Dans le pipeline, cliquez ▶ sur **apply**. Le job reprend `tfplan` de l'artefact et l'applique, sans recalculer ni poser de question :

```text
$ terraform apply tfplan
module.ec2.aws_security_group.ssh: Creating...
module.ec2.aws_instance.web: Creation complete after 13s [id=i-0abc…]
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
$ terraform output
instance_type = "t3.micro"
public_ip = "15.237.…"
ssh_command = "ssh -i ~/.ssh/alice.pem ec2-user@15.237.…"
```

![Le journal du job apply : Apply complete! Resources: 2 added, puis les outputs, dont ssh_command](assets/pl-dev-apply-log.png)

Copiez la `ssh_command` du journal, et lancez-la sur votre poste : le pare-feu est ouvert à votre IP, celle de `TF_VAR_my_ip`. Répondez `yes` à la question sur l'empreinte, puis quittez par `exit`.

```text
   ,     #_
   ~\_  ####_        Amazon Linux 2023
...
[ec2-user@ip-172-31-… ~]$
```

Dans **Operate**, puis **Environments** : l'environnement `dev` existe, avec le dernier déploiement, le job `apply`, et un bouton **Stop** relié au job `destroy` par `on_stop`.

![Operate > Environments : l'environnement dev, déployé par le pipeline ; à droite, le carré rouge est le bouton Stop](assets/pl-dev-environments.png)

> ⚠️ **`The saved plan is stale`** ou **`Saved plan is stale`** : le state a changé depuis le plan, par un autre pipeline ou un `apply` sur un poste. Un plan enregistré ne s'applique qu'au state qu'il a lu : relancez le pipeline (**Run pipeline** sur `dev`), relisez le nouveau plan, puis appliquez-le.

## 03.4 - Détruire dev par le job manuel

<!-- goal: run -->

Dans le pipeline, cliquez ▶ sur **destroy**, ou **Stop** dans *Operate > Environments* : grâce à `on_stop`, c'est le même job. Il lit le state `dev` dans GitLab et détruit ce qu'il contient :

```text
$ terraform destroy -auto-approve -var-file=$TF_ENV.tfvars
...
Destroy complete! Resources: 2 destroyed.
```

![Le journal du job destroy : Destroy complete! Resources: 2 destroyed](assets/pl-dev-destroy-log.png)

Dans la console AWS, **EC2**, **Instances** : la machine `<nom>-dev` est **Terminated**. Aucune commande qui touche l'infrastructure n'a tourné sur votre poste : le code est dans Git, le state dans GitLab, et les commandes dans le pipeline.
