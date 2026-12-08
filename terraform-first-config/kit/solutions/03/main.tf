resource "local_file" "sample" {
  content  = "Bonjour Terraform, version 2"
  filename = "${path.module}/sample.txt"
}

resource "local_file" "notes" {
  content  = "Mes notes Terraform"
  filename = "${path.module}/notes.txt"
}
