terraform {
  required_version = "= 1.17.3"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 5.100.0"
    }
  }
}

variable "prefix" {
  type    = string
  default = "deliveries/orders/"
  validation {
    condition     = can(regex("^deliveries/[a-z0-9-]+/$", var.prefix))
    error_message = "Prefix must be deliveries/<source>/ with no wildcard."
  }
}

module "storage" {
  source = "./modules/storage"
  bucket = "tf-learn-synthetic-orders"
  prefix = var.prefix
}

locals {
  network = {
    private_subnets = ["subnet-00000000000000001", "subnet-00000000000000002"]
  }
  database = {
    host       = "orders-db.invalid"
    port       = 5432
    subnet_ids = local.network.private_subnets
  }
  eks = {
    subnet_ids      = local.network.private_subnets
    service_account = "orders/delivery"
    bucket          = module.storage.bucket
    prefix          = module.storage.prefix
    workload_role   = module.storage.writer_role
    postgres_host   = local.database.host
    postgres_port   = local.database.port
  }
  monitoring = {
    source       = "orders"
    interval_min = 10
    bucket       = module.storage.bucket
    prefix       = module.storage.prefix
    reader_role  = module.storage.reader_role
  }
}

output "interfaces" {
  value = { network = local.network, database = local.database, eks = local.eks, monitoring = local.monitoring }
}

output "writer" {
  value = module.storage.writer_policy
}

output "privacy" {
  value = module.storage.privacy
}

output "reader" {
  value = module.storage.reader_policy
}
