# Changelog

Un tag = une version publiée sur byte-layers.com.


## terraform-docker-provider v2 — 2026-12-08

Rejeu complet des 5 labs après publication : tous les `verify` passent. Un défaut : en 02.4, le `verify` tombait
sur « 000 » juste après `terraform apply`, WordPress n'étant pas encore prêt, avec un message trompeur (« port
pris »). Il réessaie désormais pendant 30 s (`curl --max-time 5`), et le message « 000 » dit ce qu'il faut vérifier.
**Geste changé** (un contrôle) : section relue seule par un agent neuf (OK), 02.4 rejouée.

## terraform-first-config, terraform-docker-provider, terraform-hcl-variables, terraform-hcl-loops-modules, terraform-gitlab-state, infrastructure-as-code, terraform-state, terraform-plan-and-graph, terraform-remote-backend v1 ; stacks/terraform-essentials v1 — 2026-12-08

Stack « Les essentiels de Terraform » tirée de J2-TERRAFORM (J2-0 à J2-4) de gitops-lab-2606 ; plan, défauts de la
source et contrats dans `lake/silver/2026-12-08-terraform-j2/` (hors dépôt). Contrats validés par Boris le
2026-12-08 (« ok pour l'ensemble »). Commandes validées sur Terraform 1.17.3, provider docker 4.7.0, local 2.9.1 ;
backend http validé sur GitLab CE 19.6.2 local. Rejeu complet (replay.py) **après** publication, à la demande de
Boris. Relecture notée `layers-content-review` (grille v4), puis corrections : voir le journal de la note silver.

- **5 labs** sur une pile WordPress + MySQL : première ressource `local_file` et son state ; provider Docker et
  traduction d'un compose ; variables, secrets, objet, locals, `moved` ; `count`, `for_each`, condition, `for`,
  module appelé deux fois ; state dans le backend http de GitLab, verrou partagé.
- **4 bits** agnostiques : infrastructure as code (déclaratif, providers, cycle, OpenTofu), state, lecture du plan
  et graphe, backends distants.
- **stacks/terraform-essentials** : cinq couches, avec `beyond-ci-cd` de courses-devops ; page de rattrapage des
  labs 3 à 5.
- Seconde relecture notée de terraform-first-config (86,7) et terraform-hcl-variables (73,7), puis corrections de
  **forme** et deux `verify` élargis (`filename` avec espaces dans `${ }`, `content` vide refusé) : pas de rejeu de
  geste, le lab 1 a été rejoué en script (vert) avant ces deux retouches de contrôle.
