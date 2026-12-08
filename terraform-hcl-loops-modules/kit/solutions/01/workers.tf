variable "worker_names" {
  description = "Les noms des conteneurs de travail"
  type        = list(string)
  default     = ["alpha", "beta", "gamma"]
}

resource "docker_image" "ubuntu" {
  name = "ubuntu:24.04"
}

resource "docker_container" "worker" {
  count   = length(var.worker_names)
  name    = "${local.name_prefix}-${var.worker_names[count.index]}"
  image   = docker_image.ubuntu.image_id
  command = ["sleep", "infinity"]
}
