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
