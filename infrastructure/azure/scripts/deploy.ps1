$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $true

$EnvironmentName = if ($env:ENVIRONMENT_NAME) { $env:ENVIRONMENT_NAME } else { "dev" }
$Location = if ($env:LOCATION) { $env:LOCATION } else { "centralindia" }
$ResourceGroup = if ($env:RESOURCE_GROUP) { $env:RESOURCE_GROUP } else { "rg-serviqora-$EnvironmentName" }
$Prefix = if ($env:PREFIX) { $env:PREFIX } else { "serviqora" }
$ImageTag = if ($env:IMAGE_TAG) { $env:IMAGE_TAG } else { (Get-Date).ToUniversalTime().ToString("yyyyMMddHHmmss") }

if (-not $env:POSTGRES_ADMIN_PASSWORD) { throw "Set POSTGRES_ADMIN_PASSWORD before running this script." }
if (-not $env:APPLICATION_SECRET_KEY) { throw "Set APPLICATION_SECRET_KEY before running this script." }
if (-not $env:DEPLOYER_PRINCIPAL_ID) {
  $env:DEPLOYER_PRINCIPAL_ID = az ad signed-in-user show --query id --output tsv 2>$null
}
if (-not $env:DEPLOYER_PRINCIPAL_ID) { throw "Set DEPLOYER_PRINCIPAL_ID to the Microsoft Entra object ID of the deploying user or service principal." }
if ($env:APPLICATION_SECRET_KEY.Length -lt 32) { throw "APPLICATION_SECRET_KEY must contain at least 32 characters." }

az account show | Out-Null
az group create --name $ResourceGroup --location $Location --output none

$BootstrapOutput = az deployment group create `
  --resource-group $ResourceGroup `
  --name "serviqora-bootstrap-$ImageTag" `
  --template-file infrastructure/azure/bootstrap.bicep `
  --parameters prefix=$Prefix environmentName=$EnvironmentName location=$Location postgresAdminPassword=$env:POSTGRES_ADMIN_PASSWORD deployerPrincipalId=$env:DEPLOYER_PRINCIPAL_ID `
  --query properties.outputs.resourceNames.value `
  --output json | ConvertFrom-Json

$AcrName = $BootstrapOutput.containerRegistryName
$CaeName = $BootstrapOutput.containerAppsEnvironmentName
$KeyVaultName = $BootstrapOutput.keyVaultName
$IdentityName = $BootstrapOutput.workloadIdentityName
$AppInsightsName = $BootstrapOutput.applicationInsightsName
$StorageName = $BootstrapOutput.storageAccountName

$PostgresHost = az deployment group show --resource-group $ResourceGroup --name "serviqora-bootstrap-$ImageTag" --query properties.outputs.postgresHost.value --output tsv
$DatabaseName = az deployment group show --resource-group $ResourceGroup --name "serviqora-bootstrap-$ImageTag" --query properties.outputs.databaseName.value --output tsv
$PostgresAdminLogin = az deployment group show --resource-group $ResourceGroup --name "serviqora-bootstrap-$ImageTag" --query properties.outputs.postgresAdminLogin.value --output tsv
$EncodedPassword = [System.Uri]::EscapeDataString($env:POSTGRES_ADMIN_PASSWORD)
$DatabaseUrl = "postgresql+asyncpg://${PostgresAdminLogin}:${EncodedPassword}@${PostgresHost}:5432/${DatabaseName}?ssl=require"

Write-Host "Writing application secrets to Azure Key Vault..."
$SecretWritten = $false
for ($Attempt = 1; $Attempt -le 6; $Attempt++) {
  try {
    az keyvault secret set --vault-name $KeyVaultName --name database-url --value $DatabaseUrl --output none
    az keyvault secret set --vault-name $KeyVaultName --name application-secret-key --value $env:APPLICATION_SECRET_KEY --output none
    $SecretWritten = $true
    break
  }
  catch {
    if ($Attempt -eq 6) { throw "Unable to write Key Vault secrets after waiting for RBAC propagation." }
    Start-Sleep -Seconds 15
  }
}

Write-Host "Building backend image in Azure Container Registry..."
az acr build --registry $AcrName --image "serviqora-backend:$ImageTag" backend

Write-Host "Building frontend image in Azure Container Registry..."
az acr build --registry $AcrName --image "serviqora-frontend:$ImageTag" frontend

$WorkloadOutput = az deployment group create `
  --resource-group $ResourceGroup `
  --name "serviqora-workload-$ImageTag" `
  --template-file infrastructure/azure/workload.bicep `
  --parameters prefix=$Prefix environmentName=$EnvironmentName location=$Location containerAppsEnvironmentName=$CaeName containerRegistryName=$AcrName keyVaultName=$KeyVaultName workloadIdentityName=$IdentityName applicationInsightsName=$AppInsightsName storageAccountName=$StorageName imageTag=$ImageTag `
  --query properties.outputs `
  --output json | ConvertFrom-Json

$MigrationJob = $WorkloadOutput.migrationJobName.value
$FrontendUrl = $WorkloadOutput.frontendUrl.value

Write-Host "Running Alembic database migrations..."
az containerapp job start --resource-group $ResourceGroup --name $MigrationJob --output none

Write-Host "Deployment submitted successfully."
Write-Host "Frontend URL: $FrontendUrl"
Write-Host "Check migration execution: az containerapp job execution list -g $ResourceGroup -n $MigrationJob -o table"
