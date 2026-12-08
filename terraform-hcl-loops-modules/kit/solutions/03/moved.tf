moved {
  from = docker_container.wordpress
  to   = docker_container.wp
}

moved {
  from = docker_image.mysql
  to   = docker_image.imgs["mysql"]
}

moved {
  from = docker_image.wordpress
  to   = docker_image.imgs["wordpress"]
}
