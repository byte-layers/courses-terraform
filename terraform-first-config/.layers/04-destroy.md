---
title: "04 - Tout détruire"
description: "Détruire avec terraform destroy ce que Terraform a créé, constater que le state est vide, puis récapituler le cycle."
---

Une ressource gérée par Terraform se supprime aussi par Terraform : il retire ce qu'il a créé, et seulement cela. Cette étape est un **objectif**.

## 04.1 - Détruire ce que Terraform a créé

<!-- goal: run, observe -->

`terraform destroy` montre le plan de destruction, puis demande confirmation, comme `apply` :

```exec
cd ~/byte-layers/terraform/first && terraform destroy
```

Le plan liste les deux ressources, chacune précédée d'un `-`, « sera détruite », et conclut `Plan: 0 to add, 0 to change, 2 to destroy.` Répondez `yes` :

```text
local_file.notes: Destroying... [id=…]
local_file.sample: Destroying... [id=…]
local_file.notes: Destruction complete after 0s
local_file.sample: Destruction complete after 0s

Destroy complete! Resources: 2 destroyed.
```

Les deux fichiers ont disparu, et le state ne connaît plus rien :

```exec
terraform state list
```

La commande ne répond rien. Le fichier `terraform.tfstate`, lui, existe toujours : un state vide est encore un state, prêt pour le prochain `apply`. Vos fichiers `.tf` n'ont pas bougé : un `terraform apply` recréerait les deux fichiers à l'identique. C'est ce qui rend une infrastructure décrite **jetable** : on la détruit quand on n'en a plus besoin, et on la reconstruit quand on veut.

📖 [terraform destroy](https://developer.hashicorp.com/terraform/cli/commands/destroy)

```verify
D=~/byte-layers/terraform/first
TF=$(command -v terraform || command -v tofu)
[ -n "$TF" ] || { echo "Ni terraform ni tofu ne répondent."; exit 1; }
cd "$D" 2>/dev/null || { echo "Pas de dossier $D."; exit 1; }
[ -f terraform.tfstate ] || { echo "Pas de terraform.tfstate : avez-vous fait les étapes 02 et 03 ?"; exit 1; }
[ -z "$("$TF" state list 2>/dev/null)" ] || { echo "Le state contient encore des ressources : lancez terraform destroy et répondez yes."; exit 1; }
[ ! -f sample.txt ] && [ ! -f notes.txt ] || { echo "sample.txt ou notes.txt existe encore : terraform destroy est-il allé au bout ?"; exit 1; }
echo "Tout est détruit, le state est vide."
```

## Récap

- Un **provider** est le plugin qui parle à une plateforme ; on le déclare dans `required_providers`, avec sa `source` et une `version` épinglée. `terraform init` le télécharge et écrit le lock file, qu'on versionne.
- Une **ressource** s'écrit `resource "<type>" "<nom>" { arguments }` et se désigne par son adresse `<type>.<nom>`.
- `plan` montre ce que Terraform ferait (`+` créer, `~` modifier, `-/+` remplacer, `-` détruire), `apply` le fait après un `yes`, `destroy` défait tout.
- Le **state** (`terraform.tfstate`) est sa mémoire : Terraform compare le code, le state et la réalité, et propose de ramener la réalité au code.
- Lisez la ligne `# forces replacement` avant de dire `yes`.

Pour mettre des mots et des images sur ce state, lisez le bit [Le state de Terraform](https://byte-layers.com/fr/bits/terraform-state). Le lab [Piloter Docker avec Terraform](https://byte-layers.com/fr/labs/terraform-docker-provider) applique le même cycle à des conteneurs, des volumes et un réseau.

Vos fichiers restent dans `~/byte-layers/terraform/first`. Pour les supprimer : `rm -rf ~/byte-layers/terraform/first`.
