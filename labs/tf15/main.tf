terraform {
  required_version = "= 1.17.3"
}

variable "token" {
  type      = string
  sensitive = true
  default   = "dummy-learn-not-a-secret"
}

resource "terraform_data" "request" {
  input = var.token
}

output "token" {
  value     = terraform_data.request.input
  sensitive = true
}
