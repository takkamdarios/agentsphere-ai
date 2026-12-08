output "resource_group_name" {
  value       = azurerm_resource_group.main.name
  description = "Reference resource group name."
}

output "vnet_id" {
  value       = azurerm_virtual_network.main.id
  description = "Virtual network ID."
}

output "aks_name" {
  value       = azurerm_kubernetes_cluster.main.name
  description = "AKS cluster name (not provisioned without authorization)."
}

output "postgres_fqdn" {
  value       = azurerm_postgresql_flexible_server.main.fqdn
  description = "PostgreSQL flexible server FQDN."
  sensitive   = true
}

output "log_analytics_workspace_id" {
  value       = azurerm_log_analytics_workspace.main.id
  description = "Monitoring workspace ID."
}
