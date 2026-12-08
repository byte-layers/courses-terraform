output "free_types" {
  value = data.aws_ec2_instance_types.free.instance_types
}

output "ami" {
  value = data.aws_ami.al2023.name
}
