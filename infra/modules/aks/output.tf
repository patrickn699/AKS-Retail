output "aks-id" {
  value = resource.azurerm_kubernetes_cluster.poc-cluster.id
}
output "name" {
  value = resource.azurerm_kubernetes_cluster.poc-cluster.name
}
output "fqdn" {
  value = resource.azurerm_kubernetes_cluster.poc-cluster.fqdn
}
output "kube_config" {
  value = resource.azurerm_kubernetes_cluster.poc-cluster.kube_config_raw
}
output "kube_admin_config" {
  value = resource.azurerm_kubernetes_cluster.poc-cluster.kube_admin_config_raw
}
