---
title: "02 - Les secrets hors du code et hors de Git"
description: "Déclarer les mots de passe en variables sensitive sans valeur par défaut, les fournir par un fichier secrets.auto.tfvars ignoré par Git avec un modèle .sample versionné, puis constater que sensitive masque l'affichage sans chiffrer le state."
---

Les mots de passe ne doivent vivre ni dans `main.tf`, ni dans Git. Terraform les reçoit par un fichier de valeurs que Git ignore, et les masque à l'affichage. 02.1 est un **objectif** ; 02.2 est une **expérience** sur ce que ce masquage protège, et ce qu'il ne protège pas.

## 02.1 - Des variables sensibles, fournies par un fichier ignoré

<!-- goal: configure, secure -->

Une variable obligatoire, sans `default`, doit recevoir une valeur. Terraform en accepte de plusieurs sources :

| Source | Chargée | Usage courant |
|---|---|---|
| `terraform.tfvars` | automatiquement | les valeurs du projet |
| tout fichier `*.auto.tfvars` | automatiquement | les valeurs d'un environnement, les secrets locaux |
| `fichier.tfvars` | seulement avec `-var-file=fichier.tfvars` | un jeu de valeurs choisi à la main |
| `-var "nom=valeur"` | en ligne de commande | une valeur ponctuelle |
| une variable d'environnement `TF_VAR_nom` | automatiquement | une machine de CI, un secret injecté |

Quand une variable reçoit plusieurs valeurs, la dernière chargée gagne, dans cet ordre : `TF_VAR_…`, puis `terraform.tfvars`, puis les `*.auto.tfvars`, puis `-var` et `-var-file` dans l'ordre de la ligne de commande.

Un fichier `.tfvars` contient des lignes `nom = valeur`. On y mettra les deux mots de passe : `secrets.auto.tfvars`, chargé sans option.

L'argument `sensitive` d'une variable, mis à `true`, demande à Terraform de **masquer** sa valeur dans le plan, l'apply et les outputs.

Git doit ignorer le fichier de secrets. Le dossier n'est pas encore un dépôt : faites-en un, comme le serait un vrai projet. `git init` crée le dépôt, sans rien envoyer nulle part :

```exec
cd ~/byte-layers/terraform/wordpress && git init
```

🚧 **À écrire** : cinq fichiers.

1. Dans `variables.tf`, ajoutez deux variables sans `default` : `mysql_user_pwd` et `mysql_root_pwd`, de type `string`, marquées sensibles :

```hcl
variable "mysql_user_pwd" {
  description = "Mot de passe de l'utilisateur applicatif"
  type        = string
  # TODO : l'argument qui marque la variable comme sensible
}
# TODO : la variable mysql_root_pwd, sur le même modèle
```

2. Dans `main.tf`, remplacez les trois mots de passe écrits en dur : `${var.mysql_root_pwd}` pour `MYSQL_ROOT_PASSWORD`, `${var.mysql_user_pwd}` pour `MYSQL_PASSWORD` et `WORDPRESS_DB_PASSWORD`.
3. Créez `~/byte-layers/terraform/wordpress/secrets.auto.tfvars` avec les valeurs, les mêmes qu'avant pour ne rien changer à la base :

```hcl
mysql_user_pwd = "wp_password"
mysql_root_pwd = "MySQLRootPassword"
```

4. Créez `~/byte-layers/terraform/wordpress/.gitignore`, qui écarte le cache des providers, le state et le fichier de secrets :

```gitignore
# Terraform : le cache des providers et le state
.terraform/
*.tfstate
*.tfstate.*

# Les secrets : jamais dans Git
# TODO : le nom du fichier de secrets
```

5. Ce qui se versionne, c'est un **modèle** sans valeurs, qui dit à un collègue quelles valeurs fournir. Créez `~/byte-layers/terraform/wordpress/secrets.auto.tfvars.sample` :

```hcl
mysql_user_pwd = "<à remplir>"
mysql_root_pwd = "<à remplir>"
```

Son nom ne finit pas par `.tfvars` : Terraform ne le charge pas.

📖 [Le bloc variable : sensitive](https://developer.hashicorp.com/terraform/language/block/variable#sensitive) · [Fichiers de valeurs .tfvars](https://developer.hashicorp.com/terraform/language/values/variables#variable-definition-files) · [Git : gitignore](https://git-scm.com/docs/gitignore#_pattern_format)

```hint
Dans la variable : `sensitive   = true`. Dans le `.gitignore`, une ligne : `secrets.auto.tfvars`. Évitez `*.auto.tfvars` : cette règle cacherait aussi un futur fichier de valeurs sans secret.
```

````solution
`variables.tf` (les deux variables ajoutées) :

```hcl
variable "mysql_user_pwd" {
  description = "Mot de passe de l'utilisateur applicatif"
  type        = string
  sensitive   = true
}

variable "mysql_root_pwd" {
  description = "Mot de passe de root"
  type        = string
  sensitive   = true
}
```

Le fichier `.gitignore` :

```text
# Terraform : le cache des providers et le state
.terraform/
*.tfstate
*.tfstate.*

# Les secrets : jamais dans Git
secrets.auto.tfvars
```

`main.tf` (les lignes modifiées) :

```hcl
    "MYSQL_ROOT_PASSWORD=${var.mysql_root_pwd}",
    "MYSQL_PASSWORD=${var.mysql_user_pwd}",
    "WORDPRESS_DB_PASSWORD=${var.mysql_user_pwd}",
```

`secrets.auto.tfvars.sample`, le modèle versionné :

```hcl
mysql_user_pwd = "<à remplir>"
mysql_root_pwd = "<à remplir>"
```
````

Demandez à Git les fichiers qu'il verrait si vous vouliez les versionner :

```exec
git status --short
```

Le fichier de secrets, le state et `.terraform/` n'apparaissent pas ; le `.sample`, les `.tf`, `.gitignore` et `.terraform.lock.hcl` sont proposés (avec `compose.yaml`, si vous l'avez écrit au lab précédent), marqués `??` (pas encore suivis).

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'variable *"mysql_user_pwd"' "$D/variables.tf" 2>/dev/null || { echo "variables.tf : il manque mysql_user_pwd."; exit 1; }
grep -Eq 'variable *"mysql_root_pwd"' "$D/variables.tf" || { echo "variables.tf : il manque mysql_root_pwd."; exit 1; }
[ "$(grep -Ec 'sensitive *= *true' "$D/variables.tf")" -ge 2 ] || { echo "variables.tf : les deux mots de passe doivent porter sensitive = true."; exit 1; }
! grep -Eq 'wp_password|MySQLRootPassword' "$D/main.tf" || { echo "main.tf contient encore un mot de passe en clair."; exit 1; }
[ -f "$D/secrets.auto.tfvars" ] || { echo "Pas de secrets.auto.tfvars dans $D."; exit 1; }
[ -f "$D/secrets.auto.tfvars.sample" ] || { echo "Pas de secrets.auto.tfvars.sample dans $D."; exit 1; }
(cd "$D" && git check-ignore -q secrets.auto.tfvars) || { echo "Git n'ignore pas secrets.auto.tfvars : vérifiez .gitignore (et git init)."; exit 1; }
(cd "$D" && ! git check-ignore -q secrets.auto.tfvars.sample) || { echo "Git ignore aussi le .sample : il doit rester versionné."; exit 1; }
echo "Les secrets sont hors du code et hors de Git."
```

## 02.2 - Sensible veut dire masqué, pas chiffré

<!-- goal: observe -->

🧪 **Expérience.** Demandez le plan :

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

Terraform annonce une modification **sur place** des deux conteneurs, sans en montrer le détail :

```text
  # docker_container.db will be updated in-place
      # Warning: this attribute value will be marked as sensitive and will not
      # display in UI output after applying this change.
      ~ env                                         = (sensitive value)
...
Plan: 0 to add, 2 to change, 0 to destroy.
```

Les valeurs n'ont pas changé ; c'est leur statut : `env` contient désormais une valeur sensible, et le state doit le noter. Appliquez :

```exec
terraform apply -auto-approve
```

Cherchez maintenant le mot de passe dans le state :

```exec
grep -c wp_password terraform.tfstate
```

La commande compte les lignes qui le contiennent : `2`. Le mot de passe est **en clair** dans le state. `sensitive` masque l'affichage dans le terminal et dans les journaux d'un pipeline ; il ne chiffre rien. C'est pourquoi le state ne va jamais dans Git, et pourquoi, dès qu'on travaille à plusieurs, on le range dans un stockage protégé, ce que fait le lab [Ranger le state dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-state).

> ⚖️ Terraform connaît aussi les valeurs **ephemeral** (depuis 1.10) et les arguments *write-only* (depuis 1.11), qui ne sont jamais écrits dans le state, et OpenTofu sait chiffrer le state : deux réponses à ce problème, au-delà de ce lab.

> ⚖️ Un fichier de secrets sur un poste dépanne pour un lab. En équipe, les secrets viennent d'un coffre (HashiCorp Vault, le gestionnaire de secrets d'un cloud, les variables masquées d'une CI) et arrivent à Terraform par `TF_VAR_…`, sans fichier.

```verify
D=~/byte-layers/terraform/wordpress
TF=$(command -v terraform || command -v tofu)
OUT=$(cd "$D" && "$TF" plan -detailed-exitcode -no-color 2>&1); RC=$?
[ "$RC" = "0" ] || { echo "Le plan n'est pas vide : lancez terraform apply dans $D (code $RC)."; exit 1; }
echo "Le state est à jour, avec des valeurs sensibles."
```
