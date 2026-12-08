# courses-terraform

Les contenus Terraform de byte_layers : stack `terraform-essentials` (de la première ressource au state partagé
dans GitLab, puis une machine EC2 sur AWS). Un dossier par contenu, à plat ; chaque contenu a son `.layers/` (texte) et, pour un lab, son `kit/`
(solutions de référence).

Le parcours du stack est décrit dans `stacks/terraform-essentials/stack.yml`. Les commandes sont écrites pour
Terraform et valent aussi pour OpenTofu (`tofu` à la place de `terraform`).

Les scènes animées des bits sont générées par les scripts `<contenu>/scenes/*.py`, avec `tools/scenes/`.

Licence : CC BY-NC-SA 4.0.
