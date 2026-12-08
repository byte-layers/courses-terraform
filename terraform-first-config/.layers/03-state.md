---
title: "03 - Lire le state, changer une valeur, défaire à la main"
description: "Lire terraform.tfstate, terraform state list et terraform show ; changer le contenu du fichier et lire un remplacement (forces replacement) ; supprimer le fichier à la main et voir Terraform le recréer."
---

Après l'apply, un fichier `terraform.tfstate` est apparu à côté de vos `.tf`. C'est le **state** : la mémoire de Terraform, la liste de ce qu'il a créé et de ce qu'il en sait. 03.1 à 03.3 sont des **expériences** : vous faites un geste, puis vous lisez ce que Terraform en conclut. 03.4 est un **objectif**, à écrire sans squelette.

## 03.1 - Ce que Terraform a retenu

<!-- goal: observe -->

🧪 **Expérience.** Le state est un fichier JSON, lisible :

```exec
cd ~/byte-layers/terraform/first && cat terraform.tfstate
```

On y retrouve la ressource, sous son adresse `local_file.sample`, avec tous ses attributs : le contenu, le chemin, l'empreinte que le plan annonçait `(known after apply)`. Deux commandes le lisent pour vous, sans JSON. `terraform state list` donne les adresses des ressources connues :

```exec
terraform state list
```

Une seule adresse, celle de votre ressource :

```text
local_file.sample
```

`terraform show` affiche tout le state, en HCL :

```exec
terraform show
```

La ressource s'affiche comme un bloc HCL, avec toutes ses valeurs :

```text
# local_file.sample:
resource "local_file" "sample" {
    content              = "Bonjour Terraform !"
    filename             = "./sample.txt"
    id                   = "…"
    ...
}
```

À chaque `plan`, Terraform compare trois choses : ce que vous décrivez dans les `.tf`, ce que le state a retenu, et ce qui existe vraiment. Il ne devine rien : sans state, il ne saurait pas que `sample.txt` est à lui. C'est pourquoi on ne perd jamais ce fichier, et on ne le modifie jamais à la main.

On ne le **versionne** pas non plus dans Git : il peut contenir des secrets en clair, et deux copies chez deux collègues divergent au premier `apply`. En équipe, le state vit dans un **backend distant**, partagé et verrouillé ; c'est le sujet du dernier lab de cette série.

📖 [Terraform : State](https://developer.hashicorp.com/terraform/language/state) · [terraform state list](https://developer.hashicorp.com/terraform/cli/commands/state/list) · [terraform show](https://developer.hashicorp.com/terraform/cli/commands/show)

```verify
D=~/byte-layers/terraform/first
TF=$(command -v terraform || command -v tofu)
[ -n "$TF" ] || { echo "Ni terraform ni tofu ne répondent."; exit 1; }
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
"$TF" state list 2>/dev/null | grep -qx 'local_file.sample' || { echo "Le state ne connaît pas local_file.sample : l'apply de 02.2 est-il allé au bout ?"; exit 1; }
echo "Le state connaît local_file.sample."
```

## 03.2 - Changer le contenu : un remplacement

<!-- goal: configure, observe -->

🧪 **Expérience.** Dans `main.tf`, remplacez le texte du fichier par une phrase de votre choix, par exemple `"Bonjour Terraform, version 2"`. Avant de lancer le plan, **prédisez** : Terraform va-t-il modifier le fichier existant (`~`), ou le détruire et le recréer (`-/+`) ? Puis demandez le plan :

```exec
cd ~/byte-layers/terraform/first && terraform plan
```

Terraform sait, grâce au state, que la ressource existe ; il compare et trouve une différence :

```text
  # local_file.sample must be replaced
-/+ resource "local_file" "sample" {
      ~ content              = "Bonjour Terraform !" -> "Bonjour Terraform, version 2" # forces replacement
      ~ content_base64sha256 = "…" -> (known after apply)
        ...
      ~ id                   = "…" -> (known after apply)
        # (3 unchanged attributes hidden)
    }

Plan: 1 to add, 0 to change, 1 to destroy.
```

Le `~` en début de ligne signale un attribut qui change. Le `-/+` dit ce que Terraform va faire de la ressource : **détruire puis recréer**. La raison est écrite sur la ligne : `# forces replacement`. Pour le provider `local`, un changement de `content` force le remplacement du fichier.

D'autres ressources, d'autres attributs se modifient sur place, sans destruction : le plan écrit alors `will be updated in-place`, avec un `~` devant la ressource, et compte « 1 to change ». Lire cette ligne avant de répondre `yes` est le premier réflexe : remplacer un fichier texte ne coûte rien, remplacer une base de données peut coûter ses données.

Appliquez :

```exec
terraform apply
```

Répondez `yes`. Terraform conclut `Resources: 1 added, 0 changed, 1 destroyed.`, et `cat sample.txt` affiche votre phrase.

📖 [terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

```verify
D=~/byte-layers/terraform/first
[ -f "$D/sample.txt" ] || { echo "Pas de sample.txt dans $D : lancez terraform apply."; exit 1; }
T=$(cat "$D/sample.txt")
[ -n "$T" ] || { echo "sample.txt est vide : donnez un texte à content dans main.tf, puis terraform apply."; exit 1; }
[ "$T" != "Bonjour Terraform !" ] || { echo "sample.txt contient encore « Bonjour Terraform ! » : changez content dans main.tf, puis terraform apply."; exit 1; }
grep -qF "$T" "$D/main.tf" || { echo "sample.txt ne contient pas le texte de main.tf : lancez terraform apply et répondez yes."; exit 1; }
echo "Terraform a remplacé le fichier."
```

## 03.3 - Supprimer le fichier à la main : Terraform le recrée

<!-- goal: observe -->

🧪 **Expérience.** Que se passe-t-il si quelqu'un supprime la ressource sans passer par Terraform ? Supprimez le fichier :

```exec
cd ~/byte-layers/terraform/first && rm sample.txt
```

Le state, lui, croit toujours que le fichier existe. Demandez le plan :

```exec
terraform plan
```

Le plan propose de créer le fichier à nouveau :

```text
local_file.sample: Refreshing state... [id=…]
...
  # local_file.sample will be created
  + resource "local_file" "sample" {
...
Plan: 1 to add, 0 to change, 0 to destroy.
```

La première ligne, `Refreshing state`, est la clé : avant de comparer, Terraform demande au provider ce qui existe vraiment. Le fichier a disparu : la réalité a **dérivé** de ce que le state retenait. Terraform le constate, et propose de revenir à ce que vous décrivez. Recréez-le :

```exec
terraform apply
```

Répondez `yes` : `sample.txt` est de retour. C'est l'intérêt d'une description : elle dit ce qui doit exister, et Terraform y ramène la réalité à chaque `apply`.

> ⚖️ Ici, la dérive est un fichier supprimé. Sur une vraie infrastructure, c'est un réglage changé à la main dans une console web : le prochain `apply` le remet comme dans le code. Soit on reporte ce changement dans le code, soit on accepte qu'il soit défait.

```verify
D=~/byte-layers/terraform/first
[ -f "$D/sample.txt" ] || { echo "sample.txt n'existe pas : lancez terraform apply et répondez yes."; exit 1; }
TF=$(command -v terraform || command -v tofu)
OUT=$(cd "$D" && "$TF" plan -detailed-exitcode -no-color 2>&1); RC=$?
[ "$RC" = "0" ] || { echo "Le plan n'est pas vide (code $RC) : lancez terraform apply et répondez yes."; exit 1; }
echo "La réalité correspond de nouveau au code."
```

## 03.4 - Une seconde ressource, à vous

<!-- goal: configure, run -->

Cette section est **moins guidée** : pas de squelette.

🚧 **À écrire** : dans `main.tf`, à la suite de `sample`, ajoutez une seconde ressource `local_file`, de nom local `notes`, qui crée `notes.txt` dans le même dossier avec le texte de votre choix. Demandez le plan, lisez combien de ressources il crée et pourquoi `sample` n'y figure pas, puis appliquez.

```hint
Le même type de ressource, un autre nom local, un autre `filename` : `"${path.module}/notes.txt"`. Le plan annonce `Plan: 1 to add, 0 to change, 0 to destroy.` : `sample` est déjà conforme au code.
```

````solution
`main.tf` (la ressource ajoutée) :

```hcl
resource "local_file" "notes" {
  content  = "Mes notes Terraform"
  filename = "${path.module}/notes.txt"
}
```
````

```verify
D=~/byte-layers/terraform/first
grep -Eq 'resource *"local_file" *"notes"' "$D/main.tf" 2>/dev/null || { echo "main.tf : il manque la ressource local_file \"notes\"."; exit 1; }
[ -f "$D/notes.txt" ] || { echo "notes.txt n'existe pas : lancez terraform apply et répondez yes."; exit 1; }
TF=$(command -v terraform || command -v tofu)
(cd "$D" && "$TF" state list 2>/dev/null) | grep -qx 'local_file.notes' || { echo "Le state ne connaît pas local_file.notes."; exit 1; }
echo "Deux ressources, deux fichiers."
```
