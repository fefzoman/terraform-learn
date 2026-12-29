terraform {
  required_version = "= 1.17.3"
}

variable "environment" {
  type = string
  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "Select a synthetic dev or prod environment."
  }
}

resource "terraform_data" "delivery" {
  input = "${var.environment}/orders"
}
