[CmdletBinding()]
param(
  [string]$ClusterName = "serviqora-local"
)

$ErrorActionPreference = "Stop"
$env:KIND_EXPERIMENTAL_PROVIDER = "podman"

foreach ($Command in @("podman", "kind", "kubectl")) {
  if (-not (Get-Command $Command -ErrorAction SilentlyContinue)) {
    throw "$Command is not installed or is not available in PATH."
  }
}

podman info | Out-Null
$Existing = kind get clusters | Where-Object { $_ -eq $ClusterName }
if ($Existing) {
  Write-Host "Kind cluster '$ClusterName' already exists."
} else {
  kind create cluster --name $ClusterName --wait 120s
}

kubectl config use-context "kind-$ClusterName" | Out-Null
kubectl wait --for=condition=Ready node --all --timeout=120s
kubectl get nodes -o wide
