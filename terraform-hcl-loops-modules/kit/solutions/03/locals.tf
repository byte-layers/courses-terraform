locals {
  project     = "wp-lab"
  name_prefix = "${local.project}-${terraform.workspace}"

  db_env = {
    MYSQL_ROOT_PASSWORD = var.mysql_root_pwd
    MYSQL_DATABASE      = var.db_config.database
    MYSQL_USER          = var.db_config.user
    MYSQL_PASSWORD      = var.db_config.password
  }
}
