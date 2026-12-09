variable "learner" {
  type        = string
  description = "Votre nom : celui de la paire de clés, en minuscules"
}

variable "my_ip" {
  type        = string
  description = "Votre adresse IPv4 publique, la seule autorisée en SSH"
}

variable "environment" {
  type        = string
  description = "Le nom de l'environnement : dev, prod"
}

variable "size" {
  type        = string
  description = "La taille de la machine : micro, small"
  default     = "micro"
}
