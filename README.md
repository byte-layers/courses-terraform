# courses-terraform

Les contenus Terraform de byte_layers, en deux stacks :

- `terraform-essentials` : de la première ressource au state partagé dans GitLab, puis une machine EC2 sur AWS ;
- `terraform-gitops-aws` : la machine EC2 dans un module, deux environnements dev et prod, leurs states dans
  GitLab, et un pipeline GitLab CI qui les livre (plan à chaque push, apply et destroy manuels).
 Un dossier par contenu, à plat ; chaque contenu a son `.layers/` (texte) et, pour un lab, son `kit/`
(solutions de référence).

Le parcours de chaque stack est décrit dans `stacks/<stack>/stack.yml`. Les commandes sont écrites pour
Terraform et valent aussi pour OpenTofu (`tofu` à la place de `terraform`).

Les scènes animées des bits sont générées par les scripts `<contenu>/scenes/*.py`, avec `tools/scenes/`.

Licence : CC BY-NC-SA 4.0.
