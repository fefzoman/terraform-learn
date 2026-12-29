terraform {
  required_version = "= 1.17.3"
}

variable "feed" {
  type = object({
    source = string
    prefix = string
  })
  default = { source = "orders", prefix = "deliveries/orders/" }
}

module "delivery" {
  source = "./module"
  feed   = var.feed
}

output "delivery_key" {
  value = module.delivery.key
}
