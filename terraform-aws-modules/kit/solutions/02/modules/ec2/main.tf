data "aws_ec2_instance_types" "free" {
  filter {
    name   = "free-tier-eligible"
    values = ["true"]
  }
  filter {
    name   = "processor-info.supported-architecture"
    values = ["x86_64"]
  }
  filter {
    name   = "instance-type"
    values = ["*.${var.size}"]
  }
}

data "aws_ami" "al2023" {
  most_recent = true
  owners      = ["amazon"]
  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-x86_64"]
  }
}

resource "aws_security_group" "ssh" {
  name        = "${var.learner}-${var.environment}-ssh"
  description = "SSH depuis une seule IP"
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }
  tags = {
    Owner       = var.learner
    Environment = var.environment
  }
}

resource "aws_instance" "web" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = sort(data.aws_ec2_instance_types.free.instance_types)[0]
  key_name               = var.learner
  vpc_security_group_ids = [aws_security_group.ssh.id]
  tags = {
    Name        = "${var.learner}-${var.environment}"
    Owner       = var.learner
    Environment = var.environment
  }
}
