output "instance_type" {
  value = module.ec2.instance_type
}

output "public_ip" {
  value = module.ec2.public_ip
}

output "ssh_command" {
  value = module.ec2.ssh_command
}
