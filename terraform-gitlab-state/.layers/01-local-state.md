---
title: "01 - Ce qu'un state local ne partage pas"
description: "Repartir d'un seul environnement, versionner le code, le cloner dans le dossier d'un collègue et constater qu'il ne voit rien de l'infrastructure, puis constater que le verrou du state local ne protège qu'un poste."
---

Avant de déplacer le state, on regarde ce qui ne va pas avec un state local, en jouant les deux rôles : vous, et un collègue qui récupère le code. 01.1 est un **support** ; 01.2 et 01.3 sont des **expériences**.

## 01.1 - Une seule instance

**Rattrapage**, si vous arrivez sans le lab précédent : la [page de rattrapage](https://github.com/byte-layers/courses-terraform/blob/main/stacks/terraform-essentials/RATTRAPAGE.md#lab-5) récupère ses fichiers ; elle s'ouvre dans un nouvel onglet : revenez ici ensuite, pour lancer la commande ci-dessous.

Le lab précédent s'est terminé par la destruction de ses deux environnements. On repart du seul environnement de review : dans `main.tf` à la racine, supprimez le bloc `module "wp_staging"`, et dans `outputs.tf` l'output `staging_url`. Puis créez la pile :

```exec
cd ~/byte-layers/terraform/wordpress && terraform init && terraform apply
```

Le plan annonce `Plan: 9 to add` : les trois images, le réseau, deux volumes, trois conteneurs dont Adminer. Répondez `yes`.

```verify
D=~/byte-layers/terraform/wordpress
[ -f "$D/modules/wordpress/main.tf" ] || { echo "Pas de module dans $D : suivez la page de rattrapage (lien en 01.1)."; exit 1; }
! grep -q 'wp_staging' "$D/main.tf" || { echo "main.tf : supprimez le bloc module \"wp_staging\"."; exit 1; }
[ "$(docker inspect -f '{{.State.Running}}' review-wp 2>/dev/null)" = "true" ] || { echo "Le conteneur review-wp ne tourne pas : terraform apply dans $D."; exit 1; }
echo "L'environnement de review tourne."
```

## 01.2 - Le collègue sans state

<!-- goal: observe -->

🧪 **Expérience.** Un collègue récupère le projet par Git. Le dossier est un dépôt depuis le lab sur les variables ; versionnez-y le code. Le `.gitignore` écarte le state, `.terraform/` et le fichier de secrets :

```exec
cd ~/byte-layers/terraform/wordpress && git add . && git commit -m "Pile WordPress en module"
```

`git add .` prend tout ce que Git ne doit pas ignorer, `git commit` l'enregistre. Le collègue clone ce dépôt dans son propre dossier :

```exec
git clone ~/byte-layers/terraform/wordpress ~/byte-layers/terraform/wordpress-collegue
```

Il reçoit le code, mais pas les secrets, que Git ignore. Il les obtient autrement (un coffre, un échange en direct) ; ici, copiez le fichier :

```exec
cp ~/byte-layers/terraform/wordpress/secrets.auto.tfvars ~/byte-layers/terraform/wordpress-collegue/
```

Le collègue prépare son dossier et demande le plan :

```exec
cd ~/byte-layers/terraform/wordpress-collegue && terraform init && terraform plan
```

Le plan du collègue ne trouve rien de ce qui tourne, et veut tout créer :

```text
Plan: 9 to add, 0 to change, 0 to destroy.
```

La pile tourne, mais le collègue n'en sait rien : Terraform ne regarde que ce que son **state** contient, et le state est resté sur votre poste. S'il appliquait, Terraform tenterait de créer des conteneurs qui existent déjà, et Docker refuserait leurs noms. Sur un cloud, où les noms sont souvent libres, il créerait un **doublon** complet de l'infrastructure. **N'appliquez pas.**

> ⚖️ Envoyer le fichier de state par mail ou le committer ne règle rien : deux copies divergent dès le premier `apply`, et le state contient les mots de passe en clair.

```verify
C=~/byte-layers/terraform/wordpress-collegue
[ -f "$C/main.tf" ] || { echo "Pas de main.tf dans $C : committez puis clonez (deux blocs précédents)."; exit 1; }
[ -d "$C/.terraform" ] || { echo "Le dossier du collègue n'est pas initialisé : terraform init dans $C."; exit 1; }
[ ! -s "$C/terraform.tfstate" ] || ! grep -q '"docker_container"' "$C/terraform.tfstate" || { echo "Le collègue a un state avec des conteneurs : il ne devait pas appliquer. Lancez terraform destroy dans $C, puis terraform apply dans ~/byte-layers/terraform/wordpress."; exit 1; }
echo "Le collègue a le code, pas le state."
```

## 01.3 - Le verrou local ne protège qu'un poste

<!-- goal: observe -->

🧪 **Expérience.** Deux `apply` en même temps sur le même state le corrompraient. Terraform pose donc un **verrou** pendant qu'il travaille. Ouvrez **deux terminaux** côte à côte. Il faut un apply qui attende votre réponse : sans changement, Terraform ne pose pas de question. L'option `-replace` force le remplacement d'une ressource, ici le conteneur Adminer, qui ne porte aucune donnée. Dans le premier terminal :

```exec
cd ~/byte-layers/terraform/wordpress && terraform apply -replace='module.wp_review.docker_container.adminer[0]'
```

Les guillemets simples protègent les crochets de l'adresse, que le shell interpréterait. Le plan annonce `1 to add, 0 to change, 1 to destroy` et attend `Enter a value:`. **Ne répondez pas.** Dans le second terminal, demandez un plan sur le même dossier :

```exec
cd ~/byte-layers/terraform/wordpress && terraform plan
```

Le second Terraform est refusé, et dit qui tient le verrou :

```text
Error: Error acquiring the state lock

Error message: resource temporarily unavailable
Lock Info:
  ID:        …
  Path:      terraform.tfstate
  Operation: OperationTypeApply
  Who:       vous@votre-poste
```

Le verrou existe déjà en local : c'est un verrou sur le **fichier**, posé par le système. Il protège ce dossier, sur ce poste. Le collègue, dans son dossier, a son propre fichier : rien ne l'arrête. Répondez `no` dans le premier terminal ; le verrou est levé.

```verify
D=~/byte-layers/terraform/wordpress
TF=$(command -v terraform || command -v tofu)
OUT=$(cd "$D" && "$TF" plan -detailed-exitcode -lock-timeout=5s -no-color 2>&1); RC=$?
echo "$OUT" | grep -q 'state lock' && { echo "Le state est encore verrouillé : répondez no à l'apply en attente dans le premier terminal."; exit 1; }
[ "$RC" = "0" ] || { echo "Le plan n'est pas vide (code $RC) : avez-vous répondu yes au remplacement ? Lancez terraform apply dans $D."; exit 1; }
echo "Le verrou est levé, rien n'a changé."
```
