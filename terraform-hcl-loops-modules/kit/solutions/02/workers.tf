variable "worker_names" {
  description = "Les noms des conteneurs de travail"
  type        = list(string)
  default     = ["alpha", "beta", "gamma"]
}

resource "docker_image" "ubuntu" {
  name = "ubuntu:24.04"
}

resource "docker_container" "worker" {
  for_each = toset(var.worker_names)
  name     = "${local.name_prefix}-${each.key}"
  image    = docker_image.ubuntu.image_id
  command  = ["sleep", "infinity"]
}

moved {
  from = docker_container.worker[0]
  to   = docker_container.worker["alpha"]
}

moved {
  from = docker_container.worker[1]
  to   = docker_container.worker["beta"]
}

moved {
  from = docker_container.worker[2]
  to   = docker_container.worker["gamma"]
}
