variable "feed" {
  type = object({
    source = string
    prefix = string
  })
  validation {
    condition     = can(regex("^[a-z0-9-]+$", var.feed.source)) && var.feed.prefix == "deliveries/${var.feed.source}/"
    error_message = "Prefix must match deliveries/<source>/ for a lowercase source."
  }
}

resource "terraform_data" "delivery" {
  input = var.feed.prefix
}

output "key" {
  value = terraform_data.delivery.input
}
