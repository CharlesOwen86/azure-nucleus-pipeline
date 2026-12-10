resource "azurerm_data_factory" "nucleus" {
  count               = var.enable_data_factory && var.enable_resource_group ? 1 : 0
  name                = "adf-${local.name_prefix}"
  location            = azurerm_resource_group.nucleus[0].location
  resource_group_name = azurerm_resource_group.nucleus[0].name
  tags                = local.common_tags

  identity {
    type = "SystemAssigned"
  }

  dynamic "github_configuration" {
    for_each = var.git_account != "" && var.git_repo != "" ? [1] : []
    content {
      account_name    = var.git_account
      repository_name = var.git_repo
      branch_name     = "main"
      root_folder     = "/adf/factory"
    }
  }
}

resource "azurerm_data_factory_integration_runtime_self_hosted" "shir" {
  count           = var.enable_data_factory && var.enable_resource_group ? 1 : 0
  name            = "ir-selfhosted"
  data_factory_id = azurerm_data_factory.nucleus[0].id
}
