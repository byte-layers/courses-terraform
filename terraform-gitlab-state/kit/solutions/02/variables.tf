variable "db_config" {
  description = "Connexion de WordPress à MySQL"
  type = object({
    database = string
    user     = string
    password = string
  })
  sensitive = true
}

variable "mysql_root_pwd" {
  description = "Mot de passe de root"
  type        = string
  sensitive   = true
}
