variable "project_name" {
  type        = string
  description = "Short project name used for resource naming."
  default     = "agentsphere"
}

variable "environment" {
  type        = string
  description = "Environment label (dev/stage/prod)."
  default     = "dev"
}

variable "location" {
  type        = string
  description = "Azure region for the optional reference environment."
  default     = "westeurope"
}

variable "vnet_cidr" {
  type        = string
  description = "Virtual network CIDR."
  default     = "10.40.0.0/16"
}

variable "tags" {
  type        = map(string)
  description = "Common resource tags."
  default = {
    project    = "agentsphere-ai"
    managed_by = "terraform"
    purpose    = "portfolio-reference"
  }
}

variable "postgres_admin_password" {
  type        = string
  description = "Admin password for optional Azure PostgreSQL (never commit real secrets)."
  sensitive   = true
  default     = "ChangeMe-LocalValidate-Only-32chars!"
}
