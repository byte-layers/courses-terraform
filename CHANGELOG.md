# Changelog

Un tag = une version publiée sur byte-layers.com.

## terraform-aws-modules v2, terraform-gitlab-backend v2, terraform-gitlab-pipeline v2 — 2026-12-09

**Forme seule**, sur un retour de Boris : le dossier `~/byte-layers/terraform/aws-gitops` n'était présenté nulle part.
Le lab modules dit ce que veut dire son nom ; « Ce qu'il faut » des labs backend et pipeline, et l'étape 02 du
pipeline, disent quel lab le construit et lequel le pousse sur GitLab, avec les liens. Aucun geste changé :
`layers-check --strict`, relecture des seules parties modifiées par un agent neuf, pas de rejeu.

## stacks/terraform-gitops-aws v1 ; terraform-modules v1, terraform-project-layout v1, terraform-remote-backend v2, terraform-aws-ec2 v2, terraform-aws-modules v1, terraform-gitlab-backend v1, terraform-gitlab-pipeline v1 — 2026-12-09

Nouvelle stack « Terraform GitOps avec AWS EC2 », demandée par Boris (contrats validés le 2026-12-08/09) : la machine
EC2 du lab précédent rangée dans un module, déclinée en `dev` et `prod`, leurs states dans GitLab (backend `http`),
puis livrée par un pipeline GitLab CI (plan à chaque push, apply et destroy manuels, prod par merge request).
Terraform 1.17.3, provider aws 6.75.0, GitLab CE 19.6.2.

- **Rejeu complet** des quatre labs, sur un vrai compte AWS (eu-west-3), avec un **utilisateur de formation**
  créé par l'outil du formateur (`4.aws-intro`) et un GitLab CE local avec runner Docker de projet ; tous les `verify`
  passent, après chaque série de corrections (étapes touchées rejouées). Le rejeu a trouvé un manque dans l'outil du
  formateur : `ec2:*` ne donne pas EC2 Instance Connect ; le droit est ajouté à sa politique et prouvé sur une vraie
  machine. Le pipeline a été rejoué deux fois ; la seconde détruit prod par le bouton **Stop** (`on_stop`).
- **Relectures notées** `layers-content-review` (grille v6) par des agents neufs : bits 81,7 (modules), 80
  (layout), 75 (backend distant) ; EC2 86,7 ; modules 76,7 ; state GitLab 68,3 puis 76,7 après corrections ;
  pipeline 63,3 puis 80 après corrections (`on_stop` ajouté : sans lui, Stop ne lançait pas `destroy`). Les parties
  modifiées ensuite ont été relues par un agent neuf (un défaut de `verify` trouvé et corrigé en EC2 05).
- **terraform-aws-ec2 v2** : Instance Connect décrit dans l'ordre des faits, règle complète et droit nécessaire ;
  les `verify` de 05 acceptent cette entrée ; captures de la console ; remarque sur l'AMI qui change.
- **terraform-remote-backend v2** : un seul couple dev/prod (texte, quiz, scène), le state exclu par `.gitignore`.
- Captures prises pendant le rejeu ; les variables CI montrées sont factices.
- **Non testé** : gitlab.com (runners partagés, validation d'identité, quota de minutes), Windows, OpenTofu.


## terraform-aws-ec2 v1 ; stacks/terraform-essentials v2 — 2026-12-08

Nouveau lab, demandé par Boris : une machine EC2 de l'offre gratuite dans la région de Paris (eu-west-3), type choisi
par `aws_ec2_instance_types` (filtre `free-tier-eligible`, x86_64, micro), image Amazon Linux 2023 par `aws_ami`,
security group SSH ouvert à la seule IP de l'apprenant, paire de clés créée dans la console, connexion SSH, coupure
puis rétablissement de l'accès, destroy. Contrat validé par Boris le 2026-12-08. Commandes validées sur Terraform
1.17.3, provider aws 6.75.0, sur un vrai compte AWS.

- **Rejeu complet** sur AWS, trois fois (après écriture, après chaque relecture) : tous les `verify` passent. Le
  compte de test n'ayant plus de sous-réseau dans son VPC par défaut, le rejeu ajoute un réseau temporaire
  (fichiers hors du lab, détruits avec lui) ; un compte neuf a ces sous-réseaux d'office, et le lab dit quoi faire
  sinon.
- **Relecture notée** `layers-content-review` (grille v4) : 70,0, puis corrections (verify de 03 renforcé,
  `terraform.tfvars` et commande ssh écrits par l'apprenant, 04.3 moins guidée, coût de l'offre gratuite, schéma
  réseau, remarque sur les clés d'accès) ; **seconde relecture** des parties modifiées par un agent neuf : deux
  défauts de `verify` (filtre d'architecture, output `ssh_command`) corrigés, rejeu vert.
- **stacks/terraform-essentials** : sixième couche « Dans le cloud », avec ce lab ; prérequis : un compte AWS.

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
