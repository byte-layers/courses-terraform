---
title: "03 - Lire le state, changer une valeur, défaire à la main"
description: "Lire terraform.tfstate, terraform state list et terraform show ; changer le contenu du fichier et lire un remplacement (forces replacement) ; supprimer le fichier à la main et voir Terraform le recréer."
---

Après l'apply, un fichier `terraform.tfstate` est apparu à côté de vos `.tf`. C'est le **state** : la mémoire de Terraform, la liste de ce qu'il a créé et de ce qu'il en sait. Les trois sections sont des **expériences** : vous faites un geste, puis vous lisez ce que Terraform en conclut.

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

🧪 **Expérience.** Dans `main.tf`, changez le texte du fichier : `content = "Bonjour Terraform, version 2"`. Puis demandez le plan :

```exec
cd ~/byte-layers/terraform/first && terraform plan
```

Terraform sait, grâce au state, que la ressource existe ; il compare et trouve une différence :

```text
  # local_file.sample must be replaced
-/+ resource "local_file" "sample" {
      ~ content              = "Bonjour Terraform !" -> "Bonjour Terraform, version 2" # forces replacement
      ~ id                   = "…" -> (known after apply)
        # (3 unchanged attributes hidden)
    }

Plan: 1 to add, 0 to change, 1 to destroy.
```

Le `~` signale un attribut qui change. Le `-/+` dit ce que Terraform va en faire : **détruire puis recréer** la ressource. La raison est écrite sur la ligne : `# forces replacement`. Le provider `local` ne sait pas modifier un fichier qu'il a créé ; il le remplace. D'autres ressources, d'autres attributs se modifient sur place, sans destruction : le plan l'écrit alors `~ update in-place`, et « 1 to change ». Lire cette ligne avant de répondre `yes` est le premier réflexe : remplacer un fichier texte ne coûte rien, remplacer une base de données peut coûter ses données.

Appliquez :

```exec
terraform apply
```

Répondez `yes`. Terraform conclut `Resources: 1 added, 0 changed, 1 destroyed.`, et `cat sample.txt` affiche la nouvelle phrase.

📖 [terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

```verify
D=~/byte-layers/terraform/first
grep -q "version 2" "$D/main.tf" 2>/dev/null || { echo "main.tf : content ne contient pas « version 2 »."; exit 1; }
grep -q "version 2" "$D/sample.txt" 2>/dev/null || { echo "sample.txt n'a pas changé : lancez terraform apply et répondez yes."; exit 1; }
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
echo "Terraform a recréé sample.txt."
```
