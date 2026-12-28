"""Kubernetes deployment package for Crawler APITube.

Use ``PumpWoodCrawlerApiTubeMicroservice`` with ``DeployPumpWood``
from ``pumpwood-deploy`` to generate and apply crawler manifests.

Example:
    ```python
    from pumpwood_deploy_crawler_apitube import (
        PumpWoodCrawlerApiTubeMicroservice)

    crawler = PumpWoodCrawlerApiTubeMicroservice(
        app_version="0.0.1",
        worker_version="0.0.1",
        api_tube_access_token="...",
        microservice_password="...",
    )
    deploy.add_microservice(crawler)
    ```

Cluster prerequisites include ``StandardMicroservices`` (storage
ConfigMap, general secrets, RabbitMQ), ``PumpWoodAuthMicroservice``,
and Postgres via ``PGBouncerDatabase``.
"""
from .deploy import PumpWoodCrawlerApiTubeMicroservice

__all__ = [
    PumpWoodCrawlerApiTubeMicroservice,
]