terraform {
  required_version = "= 1.17.3"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 5.100.0"
    }
  }
}

provider "aws" {
  alias               = "platform"
  region              = "us-east-1"
  allowed_account_ids = ["111122223333"]
  assume_role {
    role_arn = "arn:aws:iam::111122223333:role/tf-learn-platform"
  }
}

provider "aws" {
  alias               = "workload"
  region              = "us-east-1"
  allowed_account_ids = ["444455556666"]
  assume_role {
    role_arn = "arn:aws:iam::444455556666:role/tf-learn-workload"
  }
}

module "identity" {
  source = "./modules/identity"
  providers = {
    aws.platform = aws.platform
    aws.workload = aws.workload
  }
}

output "accounts" {
  value = module.identity.accounts
}
