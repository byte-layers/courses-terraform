variable "with_adminer" {
  description = "Ajouter Adminer à la pile"
  type        = bool
  default     = false
}

resource "docker_image" "adminer" {
  count        = var.with_adminer ? 1 : 0
  name         = "adminer:5.5.1"
  keep_locally = true
}

resource "docker_container" "adminer" {
  count = var.with_adminer ? 1 : 0
  name  = "${var.name_prefix}-adminer"
  image = docker_image.adminer[0].image_id

  ports {
    internal = 8080
    external = 8081
  }

  networks_advanced {
    name = docker_network.wp_net.name
  }
}
