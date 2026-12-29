terraform {
  required_version = "= 1.17.3"
}

resource "terraform_data" "manifest" {
  input = "orders/12:00Z"
}

resource "terraform_data" "reader" {
  input = terraform_data.manifest.output
}

resource "terraform_data" "metric" {
  input = terraform_data.manifest.output
}

resource "terraform_data" "acceptance" {
  input = [terraform_data.reader.id, terraform_data.metric.id]
}
