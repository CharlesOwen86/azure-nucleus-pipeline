resource "azurerm_monitor_action_group" "ops" {
  count               = var.enable_monitor && var.enable_resource_group ? 1 : 0
  name                = "ag-${local.name_prefix}"
  resource_group_name = azurerm_resource_group.nucleus[0].name
  short_name          = "nucleus"
  tags                = local.common_tags

  email_receiver {
    name          = "ops"
    email_address = var.alert_email
  }
}

resource "azurerm_monitor_metric_alert" "adf_failed" {
  count               = var.enable_monitor && var.enable_data_factory && var.enable_resource_group ? 1 : 0
  name                = "alert-adf-failed-${local.name_prefix}"
  resource_group_name = azurerm_resource_group.nucleus[0].name
  scopes              = [azurerm_data_factory.nucleus[0].id]
  description         = "Harborline ADF pipeline failed runs"
  severity            = 2
  frequency           = "PT5M"
  window_size         = "PT15M"
  tags                = local.common_tags

  criteria {
    metric_namespace = "Microsoft.DataFactory/factories"
    metric_name      = "PipelineFailedRuns"
    aggregation      = "Total"
    operator         = "GreaterThan"
    threshold        = 0
  }

  action {
    action_group_id = azurerm_monitor_action_group.ops[0].id
  }
}
