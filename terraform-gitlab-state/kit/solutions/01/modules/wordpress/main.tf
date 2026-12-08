# --- Images ---
variable "images" {
  description = "Les images de la pile, par rôle"
  type        = map(string)
  default = {
    mysql     = "mysql:8.4"
    wordpress = "wordpress:7.1-apache"
  }
}

resource "docker_image" "imgs" {
  for_each     = var.images
  name         = each.value
  keep_locally = true
}

# --- Réseau ---
resource "docker_network" "wp_net" {
  name = "${var.name_prefix}-net"
}

# --- Volumes ---
resource "docker_volume" "mysql_data" {
  name = "${var.name_prefix}-mysql-data"
}

resource "docker_volume" "wp_data" {
  name = "${var.name_prefix}-wp-data"
}

# --- Conteneur db ---
resource "docker_container" "db" {
  name    = "${var.name_prefix}-db"
  image   = docker_image.imgs["mysql"].image_id
  restart = "always"
  env     = [for name, value in local.db_env : "${name}=${value}"]

  volumes {
    volume_name    = docker_volume.mysql_data.name
    container_path = "/var/lib/mysql"
  }

  networks_advanced {
    name = docker_network.wp_net.name
  }
}

# --- Conteneur wordpress ---
resource "docker_container" "wp" {
  name    = "${var.name_prefix}-wp"
  image   = docker_image.imgs["wordpress"].image_id
  restart = "always"
  env = [
    "WORDPRESS_DB_HOST=${docker_container.db.name}",
    "WORDPRESS_DB_USER=${var.db_config.user}",
    "WORDPRESS_DB_PASSWORD=${var.db_config.password}",
    "WORDPRESS_DB_NAME=${var.db_config.database}",
  ]

  ports {
    internal = 80
    external = var.wp_port
  }

  volumes {
    volume_name    = docker_volume.wp_data.name
    container_path = "/var/www/html"
  }

  networks_advanced {
    name = docker_network.wp_net.name
  }
}
