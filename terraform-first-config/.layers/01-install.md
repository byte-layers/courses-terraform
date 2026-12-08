---
title: "01 - Installer Terraform ou OpenTofu"
description: "Choisir entre Terraform et OpenTofu, installer l'un des deux selon son système, puis vérifier sa version."
---

Terraform est un seul programme, sans service à démarrer : on l'installe, et la commande `terraform` est prête. Cette étape est un **objectif** : à la fin, la commande répond dans votre terminal.

## 01.1 - Choisir entre Terraform et OpenTofu

<!-- goal: install -->

Deux programmes font la même chose. **Terraform** est édité par HashiCorp, une société d'IBM ; depuis 2023, il est sous licence **BSL** (Business Source License) : vous pouvez l'utiliser librement, y compris en entreprise, mais pas l'intégrer à un produit qui concurrence ceux de HashiCorp. En réaction, la communauté a créé **OpenTofu**, une copie (un *fork*) restée open source et gérée par la Linux Foundation.

| | Terraform | OpenTofu |
|---|---|---|
| Éditeur | HashiCorp (IBM) | Linux Foundation |
| Licence | BSL 1.1 | MPL 2.0, open source |
| Commande | `terraform` | `tofu` |
| Fichiers `.tf`, providers | les mêmes | les mêmes |

Ce lab, comme la plupart des offres d'emploi, utilise Terraform. Si votre organisation refuse la licence BSL, prenez OpenTofu : tapez `tofu` partout où le lab écrit `terraform`, et rien d'autre ne change.

Installez **l'un des deux**, selon votre système. La page officielle donne chaque méthode à jour ; voici celles qui demandent le moins d'effort :

| Système | Terraform | OpenTofu |
|---|---|---|
| macOS (Homebrew) | `brew tap hashicorp/tap` puis `brew install hashicorp/tap/terraform` | `brew install opentofu` |
| Linux Debian ou Ubuntu | le dépôt de paquets de HashiCorp (trois commandes, sur la page officielle), puis `sudo apt install terraform` | le dépôt de paquets d'OpenTofu, puis `sudo apt install tofu` |
| Windows | le binaire en `.zip`, à décompresser dans un dossier de votre `PATH` | `winget install --exact --id=OpenTofu.Tofu` |

Sous macOS, le premier `brew tap` ajoute à Homebrew le dépôt de HashiCorp : Terraform n'est plus dans le dépôt principal de Homebrew depuis son changement de licence.

📖 [Terraform : Install Terraform](https://developer.hashicorp.com/terraform/install) · [OpenTofu : Installing OpenTofu](https://opentofu.org/docs/intro/install/) · [HashiCorp : questions sur la licence BSL](https://www.hashicorp.com/license-faq)

Une fois l'installation finie, demandez sa version au programme, dans un **nouveau** terminal (un terminal ouvert avant l'installation ne connaît pas encore la commande) :

```exec
terraform version
```

Terraform répond par sa version et votre système, par exemple :

```text
Terraform v1.17.3
on darwin_arm64
```

Avec OpenTofu, `tofu version` répond `OpenTofu v1.13.11`, ou plus récent. Ce lab a été écrit avec Terraform 1.17.3 ; toute version 1.x récente convient.

`terraform -help` liste les sous-commandes : vous y retrouverez `init`, `plan`, `apply` et `destroy`, les quatre de ce lab.

```verify
if command -v terraform >/dev/null 2>&1; then
  terraform version | head -1
elif command -v tofu >/dev/null 2>&1; then
  tofu version | head -1
else
  echo "Ni terraform ni tofu ne répondent : l'installation est-elle finie ? Ouvrez un nouveau terminal, puis relancez la vérification."
  exit 1
fi
```
