[CmdletBinding()]
param(
  [string]$Namespace = "serviqora"
)

$ErrorActionPreference = "Stop"

kubectl get namespace $Namespace | Out-Null
kubectl wait --for=condition=Ready pod --all -n $Namespace --timeout=180s
kubectl get pods -n $Namespace -o wide
kubectl get services -n $Namespace
kubectl get pvc -n $Namespace
kubectl get jobs -n $Namespace

$MigrationStatus = kubectl get job serviqora-db-migrate -n $Namespace -o jsonpath='{.status.succeeded}'
if ($MigrationStatus -ne "1") {
  throw "The database migration job has not completed successfully."
}

Write-Host "Kubernetes baseline validation passed."
