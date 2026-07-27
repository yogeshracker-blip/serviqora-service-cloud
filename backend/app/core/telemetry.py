import os


def configure_telemetry() -> None:
    """Enable Azure Monitor OpenTelemetry only when Azure provides a connection string."""
    connection_string = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
    if not connection_string:
        return

    from azure.monitor.opentelemetry import configure_azure_monitor

    configure_azure_monitor(
        connection_string=connection_string,
        resource_attributes={
            "service.name": "serviqora-service-cloud-api",
        },
    )
