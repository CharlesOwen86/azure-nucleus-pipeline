data "azurerm_client_config" "current" {}

resource "azurerm_key_vault" "nucleus" {
  count                      = var.enable_key_vault && var.enable_resource_group ? 1 : 0
  name                       = "kv-${local.name_prefix}"
  location                   = azurerm_resource_group.nucleus[0].location
  resource_group_name        = azurerm_resource_group.nucleus[0].name
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  purge_protection_enabled   = false
  soft_delete_retention_days = 7
  enable_rbac_authorization  = true
  tags                       = local.common_tags
}
