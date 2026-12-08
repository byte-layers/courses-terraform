variable "wp_port" {
  description = "Port de l'hôte qui mène à WordPress"
  type        = number
  default     = 8888
}

variable "mysql_user" {
  description = "Utilisateur applicatif de MySQL"
  type        = string
  default     = "wp_user"
}

variable "mysql_user_pwd" {
  description = "Mot de passe de l'utilisateur applicatif"
  type        = string
  sensitive   = true
}

variable "mysql_root_pwd" {
  description = "Mot de passe de root"
  type        = string
  sensitive   = true
}
