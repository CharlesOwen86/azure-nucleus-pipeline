resource "azurerm_storage_data_lake_gen2_filesystem" "synapse" {
  count              = var.enable_synapse && var.enable_storage && var.enable_resource_group ? 1 : 0
  name               = "synapse"
  storage_account_id = azurerm_storage_account.lake[0].id
}

resource "azurerm_synapse_workspace" "nucleus" {
  count                                = var.enable_synapse && var.enable_storage && var.enable_resource_group ? 1 : 0
  name                                 = "syn-${local.name_prefix}"
  resource_group_name                  = azurerm_resource_group.nucleus[0].name
  location                             = azurerm_resource_group.nucleus[0].location
  storage_data_lake_gen2_filesystem_id = azurerm_storage_data_lake_gen2_filesystem.synapse[0].id
  sql_administrator_login              = var.sql_administrator_login
  sql_administrator_login_password     = var.sql_administrator_login_password
  managed_virtual_network_enabled      = false
  tags                                 = local.common_tags

  identity {
    type = "SystemAssigned"
  }

  depends_on = [terraform_data.synapse_guard]
}
