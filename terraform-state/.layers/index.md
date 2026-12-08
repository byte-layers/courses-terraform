---
title: "Le state de Terraform"
description: "Ce que contient le state de Terraform, pourquoi le plan se calcule contre lui, ce que fait le refresh, ce qu'est une dérive, et pourquoi le fichier de state ne va jamais dans Git."
tags:
  - bit
  - terraform
  - iac
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Expliquer le rôle du state de Terraform entre le code et l'infrastructure réelle, comment le plan s'en sert, ce qu'est une dérive, et pourquoi le state se protège comme un secret."
  level: beginner
  profile: [learner, professional]
  knows: ["le cycle init, plan, apply de Terraform (infrastructure-as-code)"]
  subject: [state, terraform.tfstate, identifiant de ressource, refresh, "-refresh-only", dérive, "terraform state list", "terraform state show", secrets en clair, ".gitignore"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-08
---

Terraform est déclaratif : il compare l'état voulu, écrit dans le code, à ce qui existe. Mais comment sait-il ce qui existe, et surtout ce qui est **à lui** ? Un compte chez un fournisseur contient des centaines d'objets, créés par d'autres outils, d'autres équipes, ou à la main. La réponse est le **state** : la mémoire de Terraform.

**Pour qui** : toute personne qui connaît le cycle `init`, `plan`, `apply` de Terraform, présenté dans [L'infrastructure as code avec Terraform](https://byte-layers.com/fr/bits/infrastructure-as-code).

> 📅 **Sources vérifiées le 8 décembre 2026** : developer.hashicorp.com.

# Le state de Terraform

## 1 - Le code, le state, le réel

Prenons un serveur web décrit dans `main.tf`, créé chez un fournisseur.

```scene
lesson: assets/terraform-state.scene.json
step: three
```

Terraform tient trois choses ensemble. Le **code** décrit l'état voulu. Le **réel** est ce qui existe chez le fournisseur. Entre les deux, le **state** note, pour chaque ressource du code, l'objet réel qui lui correspond : son **identifiant**, donné par le fournisseur à la création, et la valeur de ses attributs. Par défaut, c'est un fichier JSON à côté du code, `terraform.tfstate`, écrit à chaque `apply`.

Deux commandes le lisent : `terraform state list` donne l'adresse de chaque ressource suivie, `terraform state show <adresse>` le détail de l'une d'elles. Un extrait du fichier, pour un serveur :

```text
{
  "version": 4,
  "serial": 3,
  "resources": [
    {
      "type": "aws_instance",
      "name": "web",
      "instances": [
        { "attributes": { "id": "i-0abc42", "instance_type": "t3.small", … } }
      ]
    }
  ]
}
```

L'adresse `aws_instance.web` du code est reliée à l'objet `i-0abc42` du fournisseur.

## 2 - Le plan se calcule contre le state

On passe le serveur de 2 à 4 Go de mémoire dans le code.

```scene
lesson: assets/terraform-state.scene.json
step: plan
```

`terraform plan` travaille en deux temps. Le **refresh** relit d'abord le réel par l'API du fournisseur, pour chaque ressource du state, et met à jour sa copie du state. Puis le plan compare le **code** à ce state rafraîchi, et n'annonce que les différences : ici, une modification de la mémoire. L'`apply` change le réel, puis écrit le nouvel état dans le state.

Un objet que le state ne connaît pas est **invisible** pour Terraform : il ne le modifie pas, ne le supprime pas, et ne le verra jamais dans un plan.

## 3 - La dérive

Le réel peut changer sans Terraform : un geste à la main dans la console, un autre outil, une panne.

```scene
lesson: assets/terraform-state.scene.json
step: drift
```

Cet écart entre le réel et ce que Terraform croit s'appelle une **dérive**. Le refresh du plan suivant la constate : la ressource a disparu, le plan propose de la **recréer**, puisque le code la veut toujours. Si c'est un réglage qui a changé à la main, le plan propose de le **remettre** comme le code le décrit. Le code fait foi.

`terraform plan -refresh-only` montre les seules dérives, sans rien proposer d'autre ; `terraform apply -refresh-only` les enregistre dans le state, sans toucher au réel.

> ⚖️ **Remarque.** Une dérive se règle dans le code, pas à la main : si le changement fait à la console était voulu, on l'écrit dans le code ; sinon, on laisse Terraform le défaire. Corriger à la main une seconde fois ne ferait qu'ajouter un écart.

## 4 - Un fichier à protéger

Le state contient les attributs des ressources, **y compris les secrets** : mots de passe d'une base, clés générées. Ils y sont **en clair**, même pour une variable marquée `sensitive`, qui ne masque que l'affichage. Les versions récentes ont des parades partielles : Terraform n'écrit pas les valeurs `ephemeral` ni les arguments *write-only*, et OpenTofu sait chiffrer le state ; tant qu'on ne s'en sert pas, la règle est simple. D'où trois règles :

- le state ne va **jamais dans Git** : `*.tfstate` et `*.tfstate.*` dans le `.gitignore` ;
- on ne le **modifie pas à la main** : les commandes `terraform state …` le font sans le casser ;
- dès qu'on travaille à plusieurs, il quitte le poste pour un **backend distant**, partagé, verrouillé et protégé.

Pour finir, quelques situations :

```quiz
title: "Le state en situation"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un collègue supprime à la main, dans la console, une machine créée par Terraform. Que propose le plan suivant ?"
    answers:
      - "Rien : le state dit que la machine existe"
      - "De recréer la machine : le refresh voit qu'elle a disparu, et le code la veut toujours"
      - "De supprimer la ressource du code"
    correct: 2
    explanation: "Le refresh relit le réel avant de comparer : la machine absente est à recréer, puisque le code fait foi."
  - prompt: "Un compte contient une base de données créée à la main, jamais décrite dans le code. Un terraform destroy la supprime-t-il ?"
    answers:
      - "Oui, destroy supprime tout le compte"
      - "Non : elle n'est pas dans le state, Terraform ne la voit pas"
    correct: 2
    explanation: "Terraform n'agit que sur les objets que son state connaît."
  - prompt: "Une variable de mot de passe est marquée sensitive. Où sa valeur apparaît-elle en clair ?"
    answers:
      - "Nulle part : sensitive la chiffre"
      - "Dans le fichier de state"
      - "Dans la sortie de terraform plan"
    correct: 2
    explanation: "sensitive masque l'affichage du plan et de l'apply ; le state garde la valeur en clair. Il se protège comme un secret."
  - prompt: "Pourquoi ne pas committer terraform.tfstate pour le partager avec l'équipe ?"
    answers:
      - "Il contient des secrets en clair, et deux copies divergent au premier apply"
      - "Git refuse les fichiers JSON"
    correct: 1
    explanation: "Un state dans Git expose ses secrets, et chacun appliquerait sur sa propre copie. Le partage passe par un backend distant."
```

## Récap

- Le **state** relie chaque ressource du code à un objet réel : son **identifiant** et ses attributs. Par défaut, le fichier `terraform.tfstate`.
- Le plan **rafraîchit** le state depuis le réel, puis compare le code au state ; un objet absent du state est invisible pour Terraform.
- Une **dérive** est un écart entre le réel et le state ; le plan propose de remettre le réel conforme au code. `-refresh-only` la montre ou l'enregistre.
- Le state contient les secrets **en clair** : jamais dans Git, jamais modifié à la main, et en équipe dans un backend distant.

> 📖 [Terraform : le state](https://developer.hashicorp.com/terraform/language/state) · [Le mode refresh-only](https://developer.hashicorp.com/terraform/cli/commands/plan#planning-modes) · [Les données sensibles dans le state](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)

```ack
J'ai compris
```
