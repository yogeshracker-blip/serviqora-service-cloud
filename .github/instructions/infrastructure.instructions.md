---
applyTo: "{infrastructure/**,k8s/**,.github/workflows/**,scripts/**}"
---
Keep Azure Container Apps as the primary production path until an approved AKS ADR exists. Use managed identity and Key Vault references instead of static cloud credentials. Keep local Kind assets separate from AKS assets. Never commit real Kubernetes Secrets. Validate Bicep, YAML, Kustomize output, PowerShell syntax, and shell syntax before completion.
