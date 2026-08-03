[CmdletBinding()]
param(
  [string]$ClusterName = "serviqora-local",
  [string]$Tag = "local"
)

$ErrorActionPreference = "Stop"
$env:KIND_EXPERIMENTAL_PROVIDER = "podman"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "../..")).Path

Push-Location $Root
try {
  podman build -t "serviqora-backend:$Tag" ./backend
  podman build -t "serviqora-frontend:$Tag" ./frontend
  kind load docker-image "serviqora-backend:$Tag" --name $ClusterName
  kind load docker-image "serviqora-frontend:$Tag" --name $ClusterName
  podman images --format "table {{.Repository}}\t{{.Tag}}\t{{.ID}}" | Select-String "serviqora"
} finally {
  Pop-Location
}
