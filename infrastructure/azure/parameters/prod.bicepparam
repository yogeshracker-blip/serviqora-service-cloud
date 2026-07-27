using '../bootstrap.bicep'

param prefix = 'serviqora'
param environmentName = 'prod'
param location = 'centralindia'
param postgresAdminPassword = readEnvironmentVariable('POSTGRES_ADMIN_PASSWORD')
param deployerPrincipalId = readEnvironmentVariable('AZURE_DEPLOYER_PRINCIPAL_ID')
param postgresVersion = '16'
param postgresSkuName = 'Standard_D2ds_v5'
param postgresSkuTier = 'GeneralPurpose'
param enablePostgresHighAvailability = true

// Secure values are read from environment variables and are not committed.
