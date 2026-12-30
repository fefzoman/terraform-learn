terraform {
  required_providers {
    aws = {
      source = "hashicorp/aws"
    }
  }
}

variable "bucket" { type = string }
variable "prefix" {
  type = string
  validation {
    condition     = can(regex("^deliveries/[a-z0-9-]+/$", var.prefix))
    error_message = "Storage prefix must identify one source, without wildcards."
  }
}

resource "aws_s3_bucket" "delivery" {
  bucket = var.bucket
}

resource "aws_s3_bucket_public_access_block" "delivery" {
  bucket                  = aws_s3_bucket.delivery.bucket
  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "delivery" {
  bucket = aws_s3_bucket.delivery.bucket
  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_iam_role" "writer" {
  name = "tf-learn-synthetic-writer"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { AWS = "arn:aws:iam::111122223333:role/synthetic-delivery-launcher" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "writer" {
  name = "write-interval"
  role = aws_iam_role.writer.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "s3:PutObject"
      Resource = "arn:aws:s3:::${aws_s3_bucket.delivery.bucket}/${var.prefix}*"
    }]
  })
}

resource "aws_iam_role" "reader" {
  name = "tf-learn-synthetic-reader"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { AWS = "arn:aws:iam::111122223333:role/synthetic-delivery-observer" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "reader" {
  name = "read-interval"
  role = aws_iam_role.reader.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "s3:GetObject"
      Resource = "arn:aws:s3:::${aws_s3_bucket.delivery.bucket}/${var.prefix}*"
    }]
  })
}

output "bucket" { value = aws_s3_bucket.delivery.bucket }
output "prefix" { value = var.prefix }
output "writer_role" { value = aws_iam_role.writer.name }
output "writer_policy" { value = aws_iam_role_policy.writer.policy }
output "reader_role" { value = aws_iam_role.reader.name }
output "reader_policy" { value = aws_iam_role_policy.reader.policy }
output "privacy" {
  value = {
    block_public_acls       = aws_s3_bucket_public_access_block.delivery.block_public_acls
    ignore_public_acls      = aws_s3_bucket_public_access_block.delivery.ignore_public_acls
    block_public_policy     = aws_s3_bucket_public_access_block.delivery.block_public_policy
    restrict_public_buckets = aws_s3_bucket_public_access_block.delivery.restrict_public_buckets
    ownership               = aws_s3_bucket_ownership_controls.delivery.rule[0].object_ownership
  }
}
