cluster_name = "POC-cluster"
resource_group_name = "Practice-1"
location = "East US"
dns_prefix = "POC-cluster"
node_pool_name = "akspoolpoc"
node_count = 1
vm_size = "Standard_D2s_v3"
tags = {
  environment = "poc"
  project     = "aks-retail-platform"
}
max_pods = 50
orchestrator_version = "1.26.9"
os_disk_size_gb = 100
os_disk_type = "Managed"
os_sku = "Ubuntu"
scale_down_mode = "Delete"
node_pool_type = "VirtualMachineScaleSets"
workload_runtime = "OCIContainer"
kubelet_identity = {
  client_id = null
  object_id = null
  user_assigned_identity_id = null
}
api_server_access_profile = {
  authorized_ip_ranges = []
  enable_private_cluster = false
  subnet_id = null
  virtual_network_integration_enabled = false
}
network_profile = {
  "network" = {
    network_plugin = "azure"
    network_policy = "azure"
    pod_cidr = null
    service_cidr = null
    dns_service_ip = null
  }
}
autoscaler_profile = {
  "autoscaler" = {
    keda_enabled = false
    vertical_pod_autoscaler_enabled = false
  }
}
