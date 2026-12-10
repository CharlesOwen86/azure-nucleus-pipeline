locals {
  name_prefix = "${var.project_name}-${var.environment}"
  common_tags = merge(
    {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "terraform"
      Playlist    = "nucleus-azure-data-pipeline"
    },
    var.tags
  )
}

resource "terraform_data" "nucleus" {
  input = {
    project     = var.project_name
    environment = var.environment
    location    = var.location
  }
}

resource "terraform_data" "synapse_guard" {
  count = var.enable_synapse ? 1 : 0

  lifecycle {
    precondition {
      condition     = var.sql_administrator_login_password != ""
      error_message = "enable_synapse needs sql_administrator_login_password via TF_VAR (never commit it)."
    }
  }
}

resource "terraform_data" "adf_git_guard" {
  count = var.enable_data_factory && var.git_account != "" ? 1 : 0

  lifecycle {
    precondition {
      condition     = var.git_repo != ""
      error_message = "ADF Git needs git_account and git_repo together."
    }
  }
}

resource "azurerm_resource_group" "nucleus" {
  count    = var.enable_resource_group ? 1 : 0
  name     = "rg-${local.name_prefix}"
  location = var.location
  tags     = local.common_tags
}
