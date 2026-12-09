---
title: "04 - Ranger le state de prod, puis détruire"
description: "Déclarer le backend de prod sous son propre nom, l'initialiser, savoir quand GitLab crée son state, puis détruire la machine de dev depuis le state rangé dans GitLab."
---

## 04.1 - Déclarer le backend de prod sous son propre nom

> ℹ️ Le state de prod suit le même chemin que celui de dev à l'étape 03, sous un autre nom. Cette étape est un **objectif**, **moins guidée** : vous avez fait dev.

<!-- goal: configure, run -->

Le `providers.tf` de prod reçoit la même ligne `backend "http" {}` que celui de dev : copiez-le.

```exec
cd ~/byte-layers/terraform/aws-gitops/environments && cp dev/providers.tf prod/providers.tf
```

🚧 **À compléter** : créez `~/byte-layers/terraform/aws-gitops/environments/prod/backend.hcl` avec ce contenu, et remplacez chaque `____`.

```hcl
address        = "____" # comme dev, sous le nom de cet environnement
lock_address   = "____" # sur le modèle de environments/dev/backend.hcl
unlock_address = "____" # sur le modèle de environments/dev/backend.hcl
lock_method    = "POST"
unlock_method  = "DELETE"
retry_wait_min = 5
```

````solution
`environments/prod/backend.hcl`, avec le numéro de votre projet :

```hcl
address        = "https://gitlab.com/api/v4/projects/12345678/terraform/state/prod"
lock_address   = "https://gitlab.com/api/v4/projects/12345678/terraform/state/prod/lock"
unlock_address = "https://gitlab.com/api/v4/projects/12345678/terraform/state/prod/lock"
lock_method    = "POST"
unlock_method  = "DELETE"
retry_wait_min = 5
```
````

La machine de prod a été détruite à la fin du lab [Ranger la machine EC2 en module et en environnements](https://byte-layers.com/fr/labs/terraform-aws-modules) : son state local ne contient plus aucune ressource. Initialisez prod avec son backend. Terraform n'a rien à copier : il ne pose pas de question. Si votre machine de prod tourne encore, il propose de copier son state dans GitLab : répondez `yes`.

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/prod && terraform init -migrate-state -backend-config=backend.hcl
```

Supprimez le state local, qui n'est plus lu :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/prod && rm -f terraform.tfstate terraform.tfstate.backup
```

Dans **Operate**, **Terraform states**, seul `dev` est listé. GitLab crée un state à sa **première écriture** : celui de prod apparaîtra au premier `apply` de prod, que fera le pipeline du lab suivant. Le backend est pourtant prêt : prod lira et écrira son state sous le nom `prod`.

![La page Terraform states de GitLab : un seul state, dev ; prod n'a encore rien écrit](assets/gb-04-states.png)

```verify
D=~/byte-layers/terraform/aws-gitops/environments/prod
grep -q '____' "$D/backend.hcl" 2>/dev/null && { echo "prod/backend.hcl : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq '^address *= *"https?://[^"]+/api/v4/projects/[0-9]+/terraform/state/prod"' "$D/backend.hcl" || { echo "prod/backend.hcl : address doit finir par /terraform/state/prod."; exit 1; }
grep -Eq '^lock_address *= *"[^"]+/terraform/state/prod/lock"' "$D/backend.hcl" || { echo "prod/backend.hcl : lock_address doit finir par /terraform/state/prod/lock."; exit 1; }
grep -Eq '^unlock_address *= *"[^"]+/terraform/state/prod/lock"' "$D/backend.hcl" || { echo "prod/backend.hcl : unlock_address doit finir par /terraform/state/prod/lock."; exit 1; }
grep -q '/terraform/state/prod"' "$D/.terraform/terraform.tfstate" 2>/dev/null || { echo "prod n'utilise pas le state nommé prod : terraform init -migrate-state -backend-config=backend.hcl dans $D."; exit 1; }
[ -s "$D/terraform.tfstate" ] && { echo "Le state local de prod existe encore : supprimez terraform.tfstate et terraform.tfstate.backup."; exit 1; }
echo "Prod a son state dans GitLab, sous son nom."
```

## 04.2 - Détruire dev, avec son state lu dans GitLab, puis enregistrer

<!-- goal: run, observe -->

Détruisez la machine de dev ; Terraform lit son state dans GitLab, le verrouille, puis l'écrit vide. Répondez `yes` :

```exec
cd ~/byte-layers/terraform/aws-gitops/environments/dev && terraform destroy -var-file=dev.tfvars
```

`Destroy complete! Resources: 2 destroyed.` Dans **Operate**, **Terraform states**, le state `dev` vient d'être mis à jour : il existe toujours, vide de ressources.

Enregistrez les deux `backend.hcl` et les `providers.tf` modifiés, puis poussez-les : le pipeline du lab suivant en a besoin.

```exec
cd ~/byte-layers/terraform/aws-gitops && git add environments && git commit -m "Le state de dev et de prod dans le backend http de GitLab"
```

Puis poussez ce commit vers votre projet GitLab :

```exec
cd ~/byte-layers/terraform/aws-gitops && git push
```

> ℹ️ **Et sans GitLab ?** Le même geste vaut pour d'autres backends : un bucket **S3** dans le cloud d'AWS (`backend "s3"`, avec `bucket`, `key` et `use_lockfile = true` pour le verrou), ou un stockage compatible S3 sur vos serveurs, **MinIO** ou **RustFS**. Seuls le bloc `backend`, `backend.hcl` et les identifiants passés par l'environnement changent ; le code Terraform et les commandes restent les mêmes.

📖 [Le bit : les backends distants](https://byte-layers.com/fr/bits/terraform-remote-backend) · [Terraform : le backend s3](https://developer.hashicorp.com/terraform/language/backend/s3)

```verify
TF=$(command -v terraform || command -v tofu)
B=~/byte-layers/terraform/aws-gitops
git -C "$B" ls-files | grep -qx 'environments/dev/backend.hcl' || { echo "environments/dev/backend.hcl n'est pas enregistré dans Git : git add, git commit."; exit 1; }
git -C "$B" ls-files | grep -qx 'environments/prod/backend.hcl' || { echo "environments/prod/backend.hcl n'est pas enregistré dans Git : git add, git commit."; exit 1; }
git -C "$B" ls-files | grep -Eq '\.tfstate|terraform\.tfvars' && { echo "Un state ou terraform.tfvars est enregistré dans Git : retirez-le avec git rm --cached, et vérifiez .gitignore."; exit 1; }
git -C "$B" rev-parse -q --verify origin/main >/dev/null || { echo "La branche main n'est pas sur GitLab : git push -u origin main."; exit 1; }
[ -z "$(git -C "$B" log origin/main..main --oneline)" ] || { echo "Des commits ne sont pas poussés : git push."; exit 1; }
echo "Les backends sont dans Git, sur GitLab, sans aucun state."
```

## Récap

- Le projet va dans **votre projet GitLab** ; `.gitignore` garde hors de Git les **states**, **`terraform.tfvars`**, `.terraform/` et les clés ; `.terraform.lock.hcl` y reste.
- Le **backend `http`** parle à l'API de GitLab ; le bloc reste vide (`backend "http" {}`) et ses adresses viennent de **`backend.hcl`**, une **configuration partielle** passée par **`-backend-config`**.
- Un backend, plusieurs **states** : chacun son nom, le dernier mot de l'adresse, **`dev`** et **`prod`**.
- **`terraform init -migrate-state`** copie un state local vers le backend ; ensuite, le fichier local se supprime.
- Le **jeton** passe par **`TF_HTTP_USERNAME`** et **`TF_HTTP_PASSWORD`**, jamais par un fichier ; le **verrou** posé dans GitLab arrête tout le monde.

Le lab [Livrer l'infrastructure par un pipeline GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-pipeline) confie ces commandes à GitLab CI.

📖 [GitLab : state Terraform](https://docs.gitlab.com/user/infrastructure/iac/terraform_state/)
