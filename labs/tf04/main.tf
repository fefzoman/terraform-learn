terraform {
  required_version = "= 1.17.3"
}

variable "feeds" {
  type = list(object({
    source   = string
    interval = number
    enabled  = bool
  }))
  default = [
    { source = "Orders", interval = 10, enabled = true },
    { source = "Stock", interval = 10, enabled = true },
    { source = "Archive", interval = 60, enabled = false }
  ]
}

locals {
  active = { for feed in var.feeds : lower(feed.source) => feed.interval if feed.enabled }
}

resource "terraform_data" "feed" {
  for_each = local.active
  input    = each.value
}
