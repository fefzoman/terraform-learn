mock_provider "aws" {
  alias           = "platform"
  override_during = plan
  mock_data "aws_caller_identity" {
    defaults = { account_id = "111122223333" }
  }
}
mock_provider "aws" {
  alias           = "workload"
  override_during = plan
  mock_data "aws_caller_identity" {
    defaults = { account_id = "444455556666" }
  }
}

run "route_to_expected_accounts" {
  command = plan
  providers = {
    aws.platform = aws.platform
    aws.workload = aws.workload
  }

  assert {
    condition     = output.accounts.platform == "111122223333" && output.accounts.workload == "444455556666"
    error_message = "Aliases route to the wrong synthetic account."
  }
}
