resource "local_file" "sample" {
  content  = "Bonjour Terraform !"
  filename = "${path.module}/sample.txt"
}
