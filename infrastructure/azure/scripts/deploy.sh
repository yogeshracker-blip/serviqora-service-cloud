#!/usr/bin/env bash
set -euo pipefail

ENVIRONMENT_NAME="${ENVIRONMENT_NAME:-dev}"
LOCATION="${LOCATION:-centralindia}"
RESOURCE_GROUP="${RESOURCE_GROUP:-rg-serviqora-${ENVIRONMENT_NAME}}"
IMAGE_TAG="${IMAGE_TAG:-$(date -u +%Y%m%d%H%M%S)}"
PREFIX="${PREFIX:-serviqora}"

: "${POSTGRES_ADMIN_PASSWORD:?Set POSTGRES_ADMIN_PASSWORD before running this script.}"
: "${APPLICATION_SECRET_KEY:?Set APPLICATION_SECRET_KEY before running this script.}"

if [ -z "${DEPLOYER_PRINCIPAL_ID:-}" ]; then
  DEPLOYER_PRINCIPAL_ID=$(az ad signed-in-user show --query id --output tsv 2>/dev/null || true)
fi
if [ -z "${DEPLOYER_PRINCIPAL_ID:-}" ]; then
  echo "Set DEPLOYER_PRINCIPAL_ID to the Microsoft Entra object ID of the deploying user or service principal." >&2
  exit 1
fi

if [ "${#APPLICATION_SECRET_KEY}" -lt 32 ]; then
  echo "APPLICATION_SECRET_KEY must contain at least 32 characters." >&2
  exit 1
fi

az account show >/dev/null
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --output none

BOOTSTRAP_OUTPUT=$(az deployment group create \
  --resource-group "$RESOURCE_GROUP" \
  --name "serviqora-bootstrap-${IMAGE_TAG}" \
  --template-file infrastructure/azure/bootstrap.bicep \
  --parameters \
    prefix="$PREFIX" \
    environmentName="$ENVIRONMENT_NAME" \
    location="$LOCATION" \
    postgresAdminPassword="$POSTGRES_ADMIN_PASSWORD" \
    deployerPrincipalId="$DEPLOYER_PRINCIPAL_ID" \
  --query properties.outputs.resourceNames.value \
  --output json)

ACR_NAME=$(printf '%s' "$BOOTSTRAP_OUTPUT" | python -c "import json,sys; print(json.load(sys.stdin)['containerRegistryName'])")
CAE_NAME=$(printf '%s' "$BOOTSTRAP_OUTPUT" | python -c "import json,sys; print(json.load(sys.stdin)['containerAppsEnvironmentName'])")
KEY_VAULT_NAME=$(printf '%s' "$BOOTSTRAP_OUTPUT" | python -c "import json,sys; print(json.load(sys.stdin)['keyVaultName'])")
IDENTITY_NAME=$(printf '%s' "$BOOTSTRAP_OUTPUT" | python -c "import json,sys; print(json.load(sys.stdin)['workloadIdentityName'])")
APP_INSIGHTS_NAME=$(printf '%s' "$BOOTSTRAP_OUTPUT" | python -c "import json,sys; print(json.load(sys.stdin)['applicationInsightsName'])")
STORAGE_NAME=$(printf '%s' "$BOOTSTRAP_OUTPUT" | python -c "import json,sys; print(json.load(sys.stdin)['storageAccountName'])")

POSTGRES_HOST=$(az deployment group show --resource-group "$RESOURCE_GROUP" --name "serviqora-bootstrap-${IMAGE_TAG}" --query properties.outputs.postgresHost.value --output tsv)
DATABASE_NAME=$(az deployment group show --resource-group "$RESOURCE_GROUP" --name "serviqora-bootstrap-${IMAGE_TAG}" --query properties.outputs.databaseName.value --output tsv)
POSTGRES_ADMIN_LOGIN=$(az deployment group show --resource-group "$RESOURCE_GROUP" --name "serviqora-bootstrap-${IMAGE_TAG}" --query properties.outputs.postgresAdminLogin.value --output tsv)
DATABASE_URL=$(POSTGRES_ADMIN_LOGIN="$POSTGRES_ADMIN_LOGIN" POSTGRES_ADMIN_PASSWORD="$POSTGRES_ADMIN_PASSWORD" POSTGRES_HOST="$POSTGRES_HOST" DATABASE_NAME="$DATABASE_NAME" python -c "import os,urllib.parse; print(f\"postgresql+asyncpg://{os.environ['POSTGRES_ADMIN_LOGIN']}:{urllib.parse.quote(os.environ['POSTGRES_ADMIN_PASSWORD'], safe='')}@{os.environ['POSTGRES_HOST']}:5432/{os.environ['DATABASE_NAME']}?ssl=require\")")

echo "Writing application secrets to Azure Key Vault..."
for attempt in 1 2 3 4 5 6; do
  if az keyvault secret set --vault-name "$KEY_VAULT_NAME" --name database-url --value "$DATABASE_URL" --output none && \
     az keyvault secret set --vault-name "$KEY_VAULT_NAME" --name application-secret-key --value "$APPLICATION_SECRET_KEY" --output none; then
    break
  fi
  if [ "$attempt" -eq 6 ]; then
    echo "Unable to write Key Vault secrets after waiting for RBAC propagation." >&2
    exit 1
  fi
  sleep 15
done

echo "Building backend image in Azure Container Registry..."
az acr build --registry "$ACR_NAME" --image "serviqora-backend:${IMAGE_TAG}" backend

echo "Building frontend image in Azure Container Registry..."
az acr build --registry "$ACR_NAME" --image "serviqora-frontend:${IMAGE_TAG}" frontend

WORKLOAD_OUTPUT=$(az deployment group create \
  --resource-group "$RESOURCE_GROUP" \
  --name "serviqora-workload-${IMAGE_TAG}" \
  --template-file infrastructure/azure/workload.bicep \
  --parameters \
    prefix="$PREFIX" \
    environmentName="$ENVIRONMENT_NAME" \
    location="$LOCATION" \
    containerAppsEnvironmentName="$CAE_NAME" \
    containerRegistryName="$ACR_NAME" \
    keyVaultName="$KEY_VAULT_NAME" \
    workloadIdentityName="$IDENTITY_NAME" \
    applicationInsightsName="$APP_INSIGHTS_NAME" \
    storageAccountName="$STORAGE_NAME" \
    imageTag="$IMAGE_TAG" \
  --query properties.outputs \
  --output json)

MIGRATION_JOB=$(printf '%s' "$WORKLOAD_OUTPUT" | python -c "import json,sys; print(json.load(sys.stdin)['migrationJobName']['value'])")
FRONTEND_URL=$(printf '%s' "$WORKLOAD_OUTPUT" | python -c "import json,sys; print(json.load(sys.stdin)['frontendUrl']['value'])")

echo "Running Alembic database migrations..."
az containerapp job start --resource-group "$RESOURCE_GROUP" --name "$MIGRATION_JOB" --output none

echo "Deployment submitted successfully."
echo "Frontend URL: $FRONTEND_URL"
echo "Check migration execution: az containerapp job execution list -g $RESOURCE_GROUP -n $MIGRATION_JOB -o table"
