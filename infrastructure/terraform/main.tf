terraform {
  required_version = ">= 1.5.0"
  required_providers {
    null = {
      source  = "hashicorp/null"
      version = "~> 3.2"
    }
  }
}

# Optional Azure reference module will be added after local Kubernetes evidence.
# Do not treat this template alone as running cloud infrastructure.

resource "null_resource" "portfolio_placeholder" {
  triggers = {
    project = "agentsphere-ai"
  }
}
