variable "my_ip" {
  type        = string
  description = "Votre adresse IPv4 publique, la seule autorisée en SSH"
}

variable "key_name" {
  type        = string
  description = "Le nom de la paire de clés créée dans la console EC2"
  default     = "byte-layers-lab"
}
