terraform {
  required_version = "= 1.17.3"
}

variable "environment" {
  type    = string
  default = "dev"
}

variable "manifest" {
  type    = string
  default = "v1"
}

variable "observer" {
  type    = string
  default = "reader-v1"
}

resource "terraform_data" "delivery" {
  input = var.manifest
}

resource "terraform_data" "observer" {
  input = var.observer
}
