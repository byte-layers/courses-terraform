resource "docker_image" "ubuntu" {
  name = "ubuntu:24.04"
}

resource "docker_container" "demo" {
  name    = "tf-demo"
  image   = docker_image.ubuntu.image_id
  command = ["sleep", "infinity"]
}
