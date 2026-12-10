output "project_name" {
  value = var.project_name
}

output "environment" {
  value = var.environment
}

output "resource_group_name" {
  value = try(azurerm_resource_group.nucleus[0].name, "")
}

output "data_factory_name" {
  value = try(azurerm_data_factory.nucleus[0].name, "")
}

output "databricks_workspace_url" {
  value     = try(azurerm_databricks_workspace.nucleus[0].workspace_url, "")
  sensitive = false
}

output "flags" {
  value = {
    enable_resource_group = var.enable_resource_group
    enable_storage        = var.enable_storage
    enable_data_factory   = var.enable_data_factory
    enable_key_vault      = var.enable_key_vault
    enable_databricks     = var.enable_databricks
    enable_synapse        = var.enable_synapse
    enable_logic_app      = var.enable_logic_app
    enable_monitor        = var.enable_monitor
  }
}
