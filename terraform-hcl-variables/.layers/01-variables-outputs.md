---
title: "01 - Des variables en entrée, un output en sortie"
description: "Reprendre la pile WordPress du lab précédent, remplacer le port et l'utilisateur écrits en dur par des variables typées avec une valeur par défaut, et exposer l'adresse de WordPress dans un output."
---

Une configuration Terraform a des entrées et des sorties, comme une fonction : les **variables** la paramètrent, les **outputs** en exposent des valeurs. 01.1 est un **support** ; 01.2 est un **objectif**.

## 01.1 - Reprendre la pile

Si vous avez fait le lab [Piloter Docker avec Terraform](https://byte-layers.com/fr/labs/terraform-docker-provider), la pile tourne encore, ou vous l'avez arrêtée avec `docker stop`. Relancez au besoin ses conteneurs, puis vérifiez que Terraform ne voit aucune différence entre le code et la réalité :

```exec
cd ~/byte-layers/terraform/wordpress && docker start db wp adminer && terraform plan
```

`No changes. Your infrastructure matches the configuration.` : c'est le point de départ voulu.

**Rattrapage**, si vous arrivez sans le lab précédent : la [page de rattrapage](https://github.com/byte-layers/courses-terraform/blob/main/stacks/terraform-essentials/RATTRAPAGE.md#lab-3) récupère ses fichiers et monte la pile ; elle s'ouvre dans un nouvel onglet : revenez ici ensuite.

```verify
D=~/byte-layers/terraform/wordpress
[ -f "$D/main.tf" ] || { echo "Pas de main.tf dans $D : suivez la page de rattrapage (lien en 01.1)."; exit 1; }
[ "$(docker inspect -f '{{.State.Running}}' wp 2>/dev/null)" = "true" ] || { echo "Le conteneur wp ne tourne pas : docker start db wp adminer, ou terraform apply dans $D."; exit 1; }
echo "La pile est là."
```

## 01.2 - Sortir le port et l'utilisateur en variables

<!-- goal: configure, observe -->

Une variable se déclare dans un bloc `variable`, par convention dans `variables.tf` :

```hcl
variable "wp_port" {
  description = "Port de l'hôte qui mène à WordPress"
  type        = number
  default     = 8888
}
```

| Argument | Rôle |
|---|---|
| `description` | ce que la variable règle ; affiché par les outils et la documentation |
| `type` | le type attendu : `string`, `number`, `bool`, ou un type composé (étape 03) ; Terraform convertit une valeur quand il le peut (`"8888"` devient `8888`) et refuse les autres |
| `default` | la valeur prise si personne n'en donne ; sans `default`, la variable est **obligatoire** |

On la lit avec `var.<nom>` : `external = var.wp_port`. Dans une chaîne, par interpolation : `"MYSQL_USER=${var.mysql_user}"`.

Un **output** expose une valeur après l'apply : une adresse, un identifiant. Il se déclare dans un bloc `output`, par convention dans `outputs.tf`, avec son argument `value`.

🚧 **À écrire** : trois gestes.

1. Créez `~/byte-layers/terraform/wordpress/variables.tf` avec la variable `wp_port` ci-dessus et une seconde, `mysql_user`, de type `string`, valeur par défaut `"wp_user"`.
2. Dans `main.tf`, remplacez le port `8888` par `var.wp_port`, et les deux `wp_user` (dans `MYSQL_USER` et `WORDPRESS_DB_USER`) par `${var.mysql_user}`.
3. Créez `~/byte-layers/terraform/wordpress/outputs.tf` à partir de ce squelette :

```hcl
output "wordpress_url" {
  description = "Adresse de WordPress"
  # TODO : value, la chaîne http://localhost: suivie de var.wp_port
}
```

📖 [Terraform : le bloc variable](https://developer.hashicorp.com/terraform/language/block/variable#type) · [Utiliser les variables](https://developer.hashicorp.com/terraform/language/values/variables#use-input-variables-to-add-module-arguments) · [Le bloc output](https://developer.hashicorp.com/terraform/language/block/output#value)

```hint
`value = "http://localhost:${var.wp_port}"`. Dans `main.tf` : `external = var.wp_port`, sans guillemets, et `"MYSQL_USER=${var.mysql_user}"`, `"WORDPRESS_DB_USER=${var.mysql_user}"`.
```

````solution
`variables.tf` :

```hcl
variable "wp_port" {
  description = "Port de l'hôte qui mène à WordPress"
  type        = number
  default     = 8888
}

variable "mysql_user" {
  description = "Utilisateur applicatif de MySQL"
  type        = string
  default     = "wp_user"
}
```

`outputs.tf` :

```hcl
output "wordpress_url" {
  description = "Adresse de WordPress"
  value       = "http://localhost:${var.wp_port}"
}
```

`main.tf` (les lignes modifiées) :

```hcl
    "MYSQL_USER=${var.mysql_user}",
    "WORDPRESS_DB_USER=${var.mysql_user}",
    external = var.wp_port
```
````

Demandez le plan : c'est lui qui prouve que le paramétrage n'a rien changé.

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

Les conteneurs ne bougent pas ; seul l'output est nouveau :

```text
Changes to Outputs:
  + wordpress_url = "http://localhost:8888"
```

Les valeurs par défaut reproduisent exactement ce qui était écrit en dur. Appliquez, pour enregistrer l'output dans le state, puis lisez-le :

```exec
terraform apply -auto-approve && terraform output
```

`-auto-approve` saute la question `yes` : à réserver aux plans que vous venez de lire, comme ici. `terraform output` affiche `wordpress_url = "http://localhost:8888"`.

🧪 Une variable se règle aussi en ligne de commande, avec `-var` : `terraform plan -var wp_port=8890` annonce le remplacement du conteneur `wp` (`forces replacement` sur le port) et un output qui change. Ne l'appliquez pas : le reste du lab garde le port 8888.

```verify
D=~/byte-layers/terraform/wordpress
grep -Eq 'variable *"wp_port"' "$D/variables.tf" 2>/dev/null || { echo "variables.tf : il manque la variable wp_port."; exit 1; }
grep -Eq 'variable *"mysql_user"' "$D/variables.tf" || { echo "variables.tf : il manque la variable mysql_user."; exit 1; }
grep -Eq 'external *= *var\.wp_port' "$D/main.tf" || { echo "main.tf : le port doit valoir var.wp_port."; exit 1; }
! grep -q '=wp_user' "$D/main.tf" || { echo "main.tf contient encore =wp_user : remplacez les deux par \${var.mysql_user}."; exit 1; }
grep -Fq '${var.mysql_user}' "$D/main.tf" || { echo "main.tf : l'utilisateur doit valoir \${var.mysql_user}."; exit 1; }
TF=$(command -v terraform || command -v tofu)
U=$(cd "$D" && "$TF" output -raw wordpress_url 2>/dev/null)
[ "$U" = "http://localhost:8888" ] || { echo "terraform output ne donne pas wordpress_url = http://localhost:8888 (trouvé : « $U ») : avez-vous lancé terraform apply ?"; exit 1; }
echo "Les variables et l'output sont en place."
```
