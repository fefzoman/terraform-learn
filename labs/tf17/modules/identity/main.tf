terraform {
  required_providers {
    aws = {
      source                = "hashicorp/aws"
      configuration_aliases = [aws.platform, aws.workload]
    }
  }
}

data "aws_caller_identity" "platform" { provider = aws.platform }
data "aws_caller_identity" "workload" { provider = aws.workload }

output "accounts" {
  value = {
    platform = data.aws_caller_identity.platform.account_id
    workload = data.aws_caller_identity.workload.account_id
  }
}
