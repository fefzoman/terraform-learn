terraform {
  required_version = "= 1.17.3"
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "= 2.5.3"
    }
  }
}

data "local_file" "source" {
  filename = "${path.module}/source.txt"
}

resource "local_file" "delivery" {
  content         = data.local_file.source.content
  filename        = "${path.module}/delivery.txt"
  file_permission = "0600"
}
