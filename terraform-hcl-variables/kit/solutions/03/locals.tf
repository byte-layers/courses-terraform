locals {
  project     = "wp-lab"
  name_prefix = "${local.project}-${terraform.workspace}"
}
