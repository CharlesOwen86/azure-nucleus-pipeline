resource "azurerm_storage_account" "lake" {
  count                           = var.enable_storage && var.enable_resource_group ? 1 : 0
  name                            = substr(replace("st${var.project_name}${var.environment}", "-", ""), 0, 24)
  resource_group_name             = azurerm_resource_group.nucleus[0].name
  location                        = azurerm_resource_group.nucleus[0].location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  account_kind                    = "StorageV2"
  is_hns_enabled                  = true
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  tags                            = local.common_tags
}

resource "azurerm_storage_data_lake_gen2_filesystem" "bronze" {
  count              = var.enable_storage && var.enable_resource_group ? 1 : 0
  name               = "bronze"
  storage_account_id = azurerm_storage_account.lake[0].id
}

resource "azurerm_storage_data_lake_gen2_filesystem" "silver" {
  count              = var.enable_storage && var.enable_resource_group ? 1 : 0
  name               = "silver"
  storage_account_id = azurerm_storage_account.lake[0].id
}

resource "azurerm_storage_data_lake_gen2_filesystem" "gold" {
  count              = var.enable_storage && var.enable_resource_group ? 1 : 0
  name               = "gold"
  storage_account_id = azurerm_storage_account.lake[0].id
}
