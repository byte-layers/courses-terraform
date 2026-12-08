resource "docker_image" "adminer" {
  name = "adminer:5.5.1"
}

resource "docker_container" "adminer" {
  name  = "${local.name_prefix}-adminer"
  image = docker_image.adminer.image_id

  ports {
    internal = 8080
    external = 8081
  }

  networks_advanced {
    name = docker_network.wp_net.name
  }
}
