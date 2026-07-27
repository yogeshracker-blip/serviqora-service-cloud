using '../bootstrap.bicep'

param prefix = 'serviqora'
param environmentName = 'dev'
param location = 'centralindia'
param postgresAdminPassword = readEnvironmentVariable('POSTGRES_ADMIN_PASSWORD')
param deployerPrincipalId = readEnvironmentVariable('AZURE_DEPLOYER_PRINCIPAL_ID')
param postgresVersion = '16'
param postgresSkuName = 'Standard_B1ms'
param postgresSkuTier = 'Burstable'
param enablePostgresHighAvailability = false

// Secure values are read from environment variables and are not committed.
