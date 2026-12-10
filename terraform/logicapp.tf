resource "azurerm_logic_app_workflow" "adf_failure" {
  count               = var.enable_logic_app && var.enable_resource_group ? 1 : 0
  name                = "logic-adf-failure-${local.name_prefix}"
  location            = azurerm_resource_group.nucleus[0].location
  resource_group_name = azurerm_resource_group.nucleus[0].name
  tags                = local.common_tags
}
