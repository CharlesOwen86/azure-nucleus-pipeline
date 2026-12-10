variable "project_name" {
  type        = string
  description = "Name prefix for Azure resources"
  default     = "nucleus"
}

variable "environment" {
  type        = string
  description = "Workspace-style environment name (dev or prod)"
  default     = "dev"

  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "environment must be dev or prod."
  }
}

variable "location" {
  type    = string
  default = "eastus"
}

variable "git_account" {
  type        = string
  description = "GitHub account for ADF repo configuration. Empty until you opt in."
  default     = ""
}

variable "git_repo" {
  type        = string
  description = "GitHub repository name for ADF Git. Empty until you opt in."
  default     = ""
}

variable "enable_resource_group" {
  type        = bool
  description = "Create the resource group. Default off."
  default     = false
}

variable "enable_storage" {
  type        = bool
  description = "Create ADLS Gen2 storage. Default off."
  default     = false
}

variable "enable_data_factory" {
  type        = bool
  description = "Create Azure Data Factory. Default off."
  default     = false
}

variable "enable_key_vault" {
  type        = bool
  description = "Create Key Vault (no secret values). Default off."
  default     = false
}

variable "enable_databricks" {
  type        = bool
  description = "Create a Databricks workspace. Default off."
  default     = false
}

variable "enable_synapse" {
  type        = bool
  description = "Create a Synapse workspace. Default off."
  default     = false
}

variable "enable_logic_app" {
  type        = bool
  description = "Create the Logic App workflow stub. Default off."
  default     = false
}

variable "enable_monitor" {
  type        = bool
  description = "Create Monitor action group + ADF failure alert. Default off."
  default     = false
}

variable "sql_administrator_login" {
  type        = string
  description = "Synapse SQL admin login. Used only when enable_synapse is true."
  default     = "sqladminuser"
}

variable "sql_administrator_login_password" {
  type        = string
  description = "Synapse SQL admin password. Pass via TF_VAR, never commit."
  default     = ""
  sensitive   = true
}

variable "alert_email" {
  type    = string
  default = "ops@example.com"
}

variable "tags" {
  type    = map(string)
  default = {}
}
