terraform {
  required_version = "= 1.17.3"
}

resource "terraform_data" "delivery" {
  input = "101,102,103"
}
