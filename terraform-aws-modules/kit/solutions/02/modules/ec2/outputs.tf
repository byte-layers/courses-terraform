output "instance_type" {
  value = aws_instance.web.instance_type
}

output "public_ip" {
  value = aws_instance.web.public_ip
}

output "ssh_command" {
  value = "ssh -i ~/.ssh/${var.learner}.pem ec2-user@${aws_instance.web.public_ip}"
}
