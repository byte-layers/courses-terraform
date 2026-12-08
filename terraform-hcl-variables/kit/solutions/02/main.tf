# --- Images ---
resource "docker_image" "mysql" {
  name = "mysql:8.4"
}

resource "docker_image" "wordpress" {
  name = "wordpress:7.1-apache"
}

# --- Réseau ---
resource "docker_network" "wp_net" {
  name = "wp_net"
}

# --- Volumes ---
resource "docker_volume" "mysql_data" {
  name = "mysql_data"
}

resource "docker_volume" "wp_data" {
  name = "wp_data"
}

# --- Conteneur db ---
resource "docker_container" "db" {
  name    = "db"
  image   = docker_image.mysql.image_id
  restart = "always"
  env = [
    "MYSQL_ROOT_PASSWORD=${var.mysql_root_pwd}",
    "MYSQL_DATABASE=wordpress",
    "MYSQL_USER=${var.mysql_user}",
    "MYSQL_PASSWORD=${var.mysql_user_pwd}",
  ]

  volumes {
    volume_name    = docker_volume.mysql_data.name
    container_path = "/var/lib/mysql"
  }

  networks_advanced {
    name = docker_network.wp_net.name
  }
}

# --- Conteneur wordpress ---
resource "docker_container" "wordpress" {
  name    = "wp"
  image   = docker_image.wordpress.image_id
  restart = "always"
  env = [
    "WORDPRESS_DB_HOST=${docker_container.db.name}",
    "WORDPRESS_DB_USER=${var.mysql_user}",
    "WORDPRESS_DB_PASSWORD=${var.mysql_user_pwd}",
    "WORDPRESS_DB_NAME=wordpress",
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
