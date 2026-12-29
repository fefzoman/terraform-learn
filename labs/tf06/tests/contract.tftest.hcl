run "valid_feed" {
  command = plan

  assert {
    condition     = output.delivery_key == "deliveries/orders/"
    error_message = "Caller received the wrong prefix."
  }
}
