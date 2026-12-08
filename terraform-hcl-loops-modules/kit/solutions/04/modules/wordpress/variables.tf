variable "name_prefix" {
  description = "Préfixe des noms Docker de cet environnement"
  type        = string
}

variable "wp_port" {
  description = "Port de l'hôte qui mène à WordPress"
  type        = number
  default     = 8888
}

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
