[CmdletBinding()]
param(
  [string]$ClusterName = "serviqora-local",
  [switch]$DeleteCluster
)

$ErrorActionPreference = "Stop"
kubectl delete namespace serviqora --ignore-not-found=true
if ($DeleteCluster) {
  $env:KIND_EXPERIMENTAL_PROVIDER = "podman"
  kind delete cluster --name $ClusterName
}
