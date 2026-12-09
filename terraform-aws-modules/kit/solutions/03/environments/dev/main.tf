module "ec2" {
  source      = "../../modules/ec2"
  learner     = var.learner
  my_ip       = var.my_ip
  environment = var.environment
  size        = var.size
}
