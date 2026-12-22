variable "cluster_name" {
  description = "Name of the Kubernetes cluster"
  type        = string
}

variable "node_pool_name" {
  description = "Name of the default node pool"
  type        = string
}

variable "location" {
  description = "Location of the Kubernetes cluster"
  type        = string
}

variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
}

variable "dns_prefix" {
  description = "DNS prefix for the Kubernetes cluster"
  type        = string
}

variable "node_count" {
  description = "Number of nodes in the default node pool"
  type        = number
}

variable "vm_size" {
  description = "Size of the virtual machines in the default node pool"
  type        = string
}

variable "tags" {
  description = "Tags for the Kubernetes cluster"
  type        = map(string)
}

variable "node_provisioning_profile" {
  description = "Node provisioning profile for the Kubernetes cluster"
  type = object({
    default_node_pools = string
    mode    = string
  })
  default = {
    default_node_pools = "Auto"
    mode    = "Auto"
  }
}

variable "api_server_access_profile" {
  description = "API server access profile for the Kubernetes cluster"
  type = object({
    authorized_ip_ranges = list(string)
    enable_private_cluster = bool
    subnet_id = string
    virtual_network_integration_enabled = bool
  })
  default = {
    authorized_ip_ranges = []
    enable_private_cluster = false
    subnet_id = null
    virtual_network_integration_enabled = false
  }
}
variable "identity_type" {
  description = "Identity type for the Kubernetes cluster"
  type        = string
  default     = "SystemAssigned"
}
variable "max_pods" {
  description = "Maximum number of pods per node"
  type        = number
  default     = 50
}
variable "orchestrator_version" {
  description = "Kubernetes orchestrator version"
  type        = string
  default     = null
}
variable "os_disk_size_gb" {
  description = "OS disk size in GB"
  type        = number
  default     = 30
}
variable "os_disk_type" {
  description = "OS disk type"
  type        = string
  default     = "Managed"
}
variable "os_sku" {
  description = "OS SKU for the Kubernetes cluster"
  type        = string
  default     = "Ubuntu"
}
variable "scale_down_mode" {
  description = "Scale down mode for the Kubernetes cluster"
  type        = string
  default     = "Delete"
}
variable "node_pool_type" {
  description = "Node pool type for the Kubernetes cluster"
  type        = string
  default     = "VirtualMachineScaleSets"
}
variable "workload_runtime" {
  description = "Workload runtime for the Kubernetes cluster"
  type        = string
  default     = "containerd"
}
variable "kubelet_identity" {
  description = "Kubelet identity for the Kubernetes cluster"
  type = map(object({
    client_id = string
    object_id = string
    user_assigned_identity_id = string
  }))
  default = {
    "identity" = {
      client_id = null
      object_id = null
      user_assigned_identity_id = null
    }
  }
}
variable "autoscaler_profile" {
  description = "Autoscaler profile for the kubernetes cluster"
  type = map(object({
    keda_enabled = bool
    vertical_pod_autoscaler_enabled = bool
  }))
  default = {
    "autoscaler" = {
      keda_enabled = false
      vertical_pod_autoscaler_enabled = false
    }
  }
}
variable "network_profile" {
  description = "Network profile for the kubernetes cluster"
  type = map(object({
    network_plugin = string
    network_policy = string
    pod_cidr = string
    service_cidr = string
    dns_service_ip = string
  }))
  default = {
    "network" = {
      network_plugin = null
      network_policy = null
      pod_cidr = null
      service_cidr = null
      dns_service_ip = null
    }
  }
}