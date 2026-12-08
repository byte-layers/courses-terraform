module "wp_review" {
  source         = "./modules/wordpress"
  name_prefix    = "review"
  wp_port        = 8888
  with_adminer   = true
  db_config      = var.db_config
  mysql_root_pwd = var.mysql_root_pwd
}

module "wp_staging" {
  source         = "./modules/wordpress"
  name_prefix    = "staging"
  wp_port        = 8889
  db_config      = var.db_config
  mysql_root_pwd = var.mysql_root_pwd
}
