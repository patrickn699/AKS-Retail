resource "azurerm_kubernetes_cluster" "poc-cluster" {
  name                = var.cluster_name
  location            = var.location
  resource_group_name = var.resource_group_name
  dns_prefix          = var.dns_prefix

  default_node_pool {
    name       = var.node_pool_name
    node_count = var.node_count
    vm_size    = var.vm_size
    max_pods   = var.max_pods
    orchestrator_version = var.orchestrator_version
    os_disk_size_gb = var.os_disk_size_gb
    os_disk_type = var.os_disk_type
    os_sku = var.os_sku
    scale_down_mode = var.scale_down_mode
    type = var.node_pool_type
    workload_runtime = var.workload_runtime
  }

  dynamic node_provisioning_profile {
    for_each = var.node_provisioning_profile != null ? [var.node_provisioning_profile] : []
    content {
      default_node_pools = node_provisioning_profile.value.default_node_pools
      mode    = node_provisioning_profile.value.mode
    }
  }

  dynamic api_server_access_profile {
    for_each = var.api_server_access_profile != null ? [var.api_server_access_profile] : []
    content {
      authorized_ip_ranges = api_server_access_profile.value.authorized_ip_ranges
      subnet_id = api_server_access_profile.value.subnet_id
      virtual_network_integration_enabled = api_server_access_profile.value.virtual_network_integration_enabled
    }
  }

  dynamic "workload_autoscaler_profile" {
    for_each = var.autoscaler_profile != null ? var.autoscaler_profile : {}
    content {
      keda_enabled = workload_autoscaler_profile.value.keda_enabled
      vertical_pod_autoscaler_enabled = workload_autoscaler_profile.value.vertical_pod_autoscaler_enabled
    }
  }

  dynamic "network_profile" {
    for_each = var.network_profile != null ? var.network_profile: {}
    content {
      network_plugin = network_profile.value.network_plugin
      network_policy = network_profile.value.network_policy
      pod_cidr = network_profile.value.pod_cidr
      service_cidr = network_profile.value.service_cidr
      dns_service_ip = network_profile.value.dns_service_ip
    }
  }

   identity {
    type = var.identity_type
  }

  dynamic "kubelet_identity" {
    for_each = var.kubelet_identity != null && var.identity_type == "UserAssigned" ? var.kubelet_identity : {}
    content {
      client_id = kubelet_identity.value.client_id
      object_id = kubelet_identity.value.object_id
      user_assigned_identity_id = kubelet_identity.value.user_assigned_identity_id
    }
  }




  

  


 

  tags = var.tags
}