resource "azurerm_databricks_workspace" "nucleus" {
  count                         = var.enable_databricks && var.enable_resource_group ? 1 : 0
  name                          = "dbw-${local.name_prefix}"
  resource_group_name           = azurerm_resource_group.nucleus[0].name
  location                      = azurerm_resource_group.nucleus[0].location
  sku                           = "standard"
  managed_resource_group_name   = "rg-${local.name_prefix}-dbw"
  public_network_access_enabled = true
  tags                          = local.common_tags
}
