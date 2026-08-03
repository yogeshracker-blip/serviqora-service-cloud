[CmdletBinding()]
param(
  [string]$ClusterName = "serviqora-local",
  [switch]$ResetData
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "../..")).Path
$Overlay = Join-Path $Root "k8s/overlays/local-kind"
$SecretFile = Join-Path $Overlay "secret.env"

kubectl config use-context "kind-$ClusterName" | Out-Null
if ($ResetData) {
  kubectl delete namespace serviqora --ignore-not-found=true
}

$Rng = [Security.Cryptography.RandomNumberGenerator]::Create()
try {
  $PasswordBytes = New-Object byte[] 24
  $SecretBytes = New-Object byte[] 48
  $Rng.GetBytes($PasswordBytes)
  $Rng.GetBytes($SecretBytes)
  $PostgresPassword = [Convert]::ToBase64String($PasswordBytes).Replace("/", "A").Replace("+", "B")
  $SecretKey = [Convert]::ToBase64String($SecretBytes)
} finally {
  $Rng.Dispose()
}

$SecretLines = @(
  "POSTGRES_PASSWORD=$PostgresPassword"
  "DATABASE_URL=postgresql+asyncpg://serviqora:$PostgresPassword@postgres-dev:5432/serviqora"
  "SECRET_KEY=$SecretKey"
)
$SecretLines | Set-Content -Path $SecretFile -Encoding Ascii

try {
  kubectl apply -k $Overlay
  kubectl rollout status statefulset/postgres-dev -n serviqora --timeout=180s

  kubectl delete job serviqora-db-migrate -n serviqora --ignore-not-found=true
  kubectl apply -k $Overlay
  kubectl wait --for=condition=complete job/serviqora-db-migrate -n serviqora --timeout=240s

  kubectl rollout status deployment/serviqora-backend -n serviqora --timeout=180s
  kubectl rollout status deployment/serviqora-frontend -n serviqora --timeout=180s
  kubectl get all -n serviqora
} finally {
  Remove-Item $SecretFile -Force -ErrorAction SilentlyContinue
}

Write-Host "Run these in separate PowerShell windows:"
Write-Host "kubectl port-forward service/frontend 8080:80 -n serviqora"
Write-Host "kubectl port-forward service/backend 8000:8000 -n serviqora"
