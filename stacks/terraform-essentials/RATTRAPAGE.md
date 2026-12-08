# Rattrapage : reprendre un lab du stack « Les essentiels de Terraform »

Les labs 3, 4 et 5 repartent de la pile WordPress telle que le lab précédent l'a laissée, dans
`~/byte-layers/terraform/wordpress`. Si vous arrivez sans avoir fait le lab précédent, recréez cet état ici, puis
revenez au lab. Chaque rattrapage récupère la solution du lab précédent dans ce dépôt : il se suffit à lui-même.

Les labs, dans l'ordre : 1 [Créer sa première ressource Terraform](https://byte-layers.com/fr/labs/terraform-first-config), 2 [Piloter Docker avec Terraform](https://byte-layers.com/fr/labs/terraform-docker-provider), 3 [Paramétrer une configuration Terraform](https://byte-layers.com/fr/labs/terraform-hcl-variables), 4 [Boucler et factoriser avec des modules](https://byte-layers.com/fr/labs/terraform-hcl-loops-modules), 5 [Ranger le state dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-state).

Il vous faut Terraform (ou OpenTofu : tapez `tofu` au lieu de `terraform`), Docker qui tourne, Git et `curl`. Partez
d'un dossier `~/byte-layers/terraform/wordpress` vide ou absent, et sans conteneur nommé comme ceux de la pile
(`docker ps -a` pour le vérifier) : Docker refuse deux conteneurs du même nom.

## Lab 3

Pour [Paramétrer une configuration Terraform](https://byte-layers.com/fr/labs/terraform-hcl-variables), sans le lab
[Piloter Docker avec Terraform](https://byte-layers.com/fr/labs/terraform-docker-provider).

Récupérez les trois fichiers de la solution du lab 2 :

```bash
mkdir -p ~/byte-layers/terraform/wordpress && cd ~/byte-layers/terraform/wordpress && B=https://raw.githubusercontent.com/byte-layers/courses-terraform/main/terraform-docker-provider/kit/solutions/03 && for f in providers.tf main.tf adminer.tf; do curl -fsSO "$B/$f"; done
```

`curl -fsSO` télécharge chaque fichier sous son nom (`-O`), en silence (`-s`), et échoue sur une erreur (`-f`).

Montez la pile : près de 2 Go d'images à télécharger la première fois.

```bash
terraform init && terraform apply -auto-approve
```

Les conteneurs `db`, `wp` et `adminer` tournent. Revenez au lab, étape 01.

## Lab 4

Pour [Boucler et factoriser avec des modules](https://byte-layers.com/fr/labs/terraform-hcl-loops-modules), sans le lab
[Paramétrer une configuration Terraform](https://byte-layers.com/fr/labs/terraform-hcl-variables).

Récupérez les fichiers de la solution du lab 3 :

```bash
mkdir -p ~/byte-layers/terraform/wordpress && cd ~/byte-layers/terraform/wordpress && B=https://raw.githubusercontent.com/byte-layers/courses-terraform/main/terraform-hcl-variables/kit/solutions/03 && for f in providers.tf main.tf variables.tf locals.tf moved.tf adminer.tf outputs.tf .gitignore secrets.auto.tfvars.sample; do curl -fsSO "$B/$f"; done
```

Créez le fichier de secrets, que Git ignore :

```bash
cat > secrets.auto.tfvars <<'EOF2'
db_config = {
  database = "wordpress"
  user     = "wp_user"
  password = "wp_password"
}
mysql_root_pwd = "MySQLRootPassword"
EOF2
```

Faites du dossier un dépôt Git, comme au lab 3, puis montez la pile :

```bash
git init && terraform init && terraform apply -auto-approve
```

Les conteneurs `wp-lab-default-db`, `wp-lab-default-wp` et `wp-lab-default-adminer` tournent. Revenez au lab, étape 01.

## Lab 5

Pour [Ranger le state dans GitLab](https://byte-layers.com/fr/labs/terraform-gitlab-state), sans le lab
[Boucler et factoriser avec des modules](https://byte-layers.com/fr/labs/terraform-hcl-loops-modules).

Récupérez les fichiers de la racine, puis ceux du module :

```bash
mkdir -p ~/byte-layers/terraform/wordpress/modules/wordpress && cd ~/byte-layers/terraform/wordpress && B=https://raw.githubusercontent.com/byte-layers/courses-terraform/main/terraform-gitlab-state/kit/solutions/01 && for f in providers.tf main.tf variables.tf outputs.tf .gitignore secrets.auto.tfvars.sample; do curl -fsSO "$B/$f"; done
```

```bash
cd ~/byte-layers/terraform/wordpress/modules/wordpress && B=https://raw.githubusercontent.com/byte-layers/courses-terraform/main/terraform-gitlab-state/kit/solutions/01/modules/wordpress && for f in main.tf adminer.tf locals.tf variables.tf outputs.tf versions.tf; do curl -fsSO "$B/$f"; done
```

Créez le fichier de secrets, à la racine :

```bash
cd ~/byte-layers/terraform/wordpress && cat > secrets.auto.tfvars <<'EOF2'
db_config = {
  database = "wordpress"
  user     = "wp_user"
  password = "wp_password"
}
mysql_root_pwd = "MySQLRootPassword"
EOF2
```

Faites du dossier un dépôt Git :

```bash
git init
```

L'étape 01 du lab lance `terraform init` et `terraform apply`. Revenez au lab, étape 01.
