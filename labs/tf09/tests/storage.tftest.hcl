mock_provider "aws" {}

run "private_storage" {
  command = plan

  assert {
    condition = (
      output.privacy.block_public_acls &&
      output.privacy.ignore_public_acls &&
      output.privacy.block_public_policy &&
      output.privacy.restrict_public_buckets &&
      output.privacy.ownership == "BucketOwnerEnforced"
    )
    error_message = "All four public-access blocks and bucket ownership are required."
  }

  assert {
    condition = (
      output.interfaces.eks.bucket == output.interfaces.monitoring.bucket &&
      output.interfaces.eks.prefix == "deliveries/orders/" &&
      output.interfaces.eks.prefix == output.interfaces.monitoring.prefix &&
      output.interfaces.eks.workload_role != output.interfaces.monitoring.reader_role &&
      output.interfaces.eks.postgres_host == output.interfaces.database.host
    )
    error_message = "The delivery and observer interfaces disagree."
  }
}

run "scoped_write" {
  command = plan

  assert {
    condition     = length(jsondecode(output.writer).Statement) == 1 && jsondecode(output.writer).Statement[0].Action == "s3:PutObject"
    error_message = "Writer action must be exactly s3:PutObject."
  }
  assert {
    condition = (
      jsondecode(output.writer).Statement[0].Effect == "Allow" &&
      jsondecode(output.writer).Statement[0].Resource == "arn:aws:s3:::tf-learn-synthetic-orders/deliveries/orders/*"
    )
    error_message = "Writer scope must be exactly the synthetic orders prefix."
  }
}

run "scoped_read" {
  command = plan

  assert {
    condition = jsondecode(output.reader).Statement == jsondecode(jsonencode([{
      Effect   = "Allow"
      Action   = "s3:GetObject"
      Resource = "arn:aws:s3:::tf-learn-synthetic-orders/deliveries/orders/*"
    }]))
    error_message = "Reader must only get an object in the synthetic orders prefix."
  }
}

run "reject_invalid_prefix" {
  command = plan

  variables {
    prefix = "deliveries/*/"
  }

  expect_failures = [var.prefix]
}
