# Databricks secret scope (Key Vault backed)

Do **not** paste secret values here. On the workspace:

```text
databricks secrets create-scope --scope nucleus-kv --scope-backend-type AZURE_KEYVAULT \
  --resource-id /subscriptions/<id>/resourceGroups/rg-nucleus-dev/providers/Microsoft.KeyVault/vaults/kv-nucleus-dev \
  --dns-name https://kv-nucleus-dev.vault.azure.net/
```

| Scope | Key name | Lives in |
| --- | --- | --- |
| `nucleus-kv` | `adls-access-key` | Azure Key Vault |
| `nucleus-kv` | `onprem-file-password` | Azure Key Vault |

Notebooks call `dbutils.secrets.get(scope="nucleus-kv", key="adls-access-key")`. ADF linked services use the same Key Vault secret names (`ls_key_vault`).
