terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.75.0"
    }
  }

  backend "http" {}
}

provider "aws" {
  region = "eu-west-3"
}
