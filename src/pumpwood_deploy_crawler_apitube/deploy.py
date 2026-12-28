"""Kubernetes deployment manifests for Crawler APITube.

This module builds Secret, Deployment, and Service YAML files for
``pumpwood-crawler-apitube-app`` and ``pumpwood-crawler-apitube-worker``.
Manifests are registered with
``DeployPumpWood.add_microservice`` from ``pumpwood-deploy``.

Storage bucket and type are read from the cluster ``storage``
ConfigMap deployed by ``StandardMicroservices``. The cluster must
also provide ``general-secrets``, ``rabbitmq-main-secrets``, and
storage keys before crawler pods can start.

PgBouncer is not created here. The cluster deploy script adds
``PGBouncerDatabase`` and passes its service name as ``db_host``.
"""
import base64
from importlib import resources
from pumpwood_deploy.abc import BasePumpwoodDeployMicroservice
from pumpwood_deploy.type import (
    PumpwoodDeploy, PumpwoodDeploySecret, PumpwoodDeployDeployment)


secrets = resources.files('pumpwood_deploy_crawler_apitube')\
    .joinpath('resources/secrets.yml')\
    .read_text(encoding='utf-8')
app_deployment = resources.files('pumpwood_deploy_crawler_apitube')\
    .joinpath('resources/deploy__app.yml')\
    .read_text(encoding='utf-8')
worker_deployment = resources.files('pumpwood_deploy_crawler_apitube')\
    .joinpath('resources/deploy__worker.yml')\
    .read_text(encoding='utf-8')


class PumpWoodCrawlerApiTubeMicroservice(
        BasePumpwoodDeployMicroservice):
    """Deploy Kubernetes manifests for Crawler APITube.

    The app exposes ``CrawlerApitubeNewsQueue`` APIs. One worker
    Deployment consumes ``CrawlerApitubeNewsQueue__on_queue`` (see
    ``pumpwood-crawler-apitube`` worker settings).

    Renders secrets, app Service/Deployment, and worker Deployment.
    """

    def __init__(
            self,
            app_version: str,
            worker_version: str,
            api_tube_access_token: str = "",
            microservice_password: str = (
                "microservice--crawler-apitube"),  # noqa: S107
            db_username: str = "pumpwood",
            db_password: str = "pumpwood",  # noqa: S107
            db_host: str = (
                "postgres-pumpwood-crawler-apitube"),
            db_port: str = "5432",
            db_database: str = "pumpwood_crawler_apitube",
            repository: str = (
                "gcr.io/repositorio-geral-170012"),
            app_debug: str = "FALSE",
            app_replicas: int = 1,
            app_timeout: int = 300,
            app_workers: int = 10,
            app_limits_memory: str = "4Gi",
            app_limits_cpu: str = "3000m",
            app_requests_memory: str = "1Gi",
            app_requests_cpu: str = "500m",
            worker_debug: str = "FALSE",
            worker_replicas: int = 1,
            worker_limits_memory: str = "4Gi",
            worker_limits_cpu: str = "2000m",
            worker_requests_memory: str = "20Mi",
            worker_requests_cpu: str = "1m"):
        """Initialize Crawler APITube deployment configuration.

        Args:
            app_version (str):
                Container image tag for
                ``pumpwood-crawler-apitube-app``.
            worker_version (str):
                Container image tag for
                ``pumpwood-crawler-apitube-worker``.
            api_tube_access_token (str):
                APITube API key (Secret ``api_tube_access_token``).
                Defaults to ``""``.
            microservice_password (str):
                Password for the
                ``microservice--crawler-apitube`` service
                user. Defaults to
                ``microservice--crawler-apitube``.
            db_username (str):
                Postgres connection username. Defaults to
                ``pumpwood``.
            db_password (str):
                Postgres connection password. Defaults to
                ``pumpwood``.
            db_host (str):
                Postgres hostname, usually a PgBouncer service.
                Defaults to
                ``postgres-pumpwood-crawler-apitube``.
            db_port (str):
                Postgres port. Defaults to ``5432``.
            db_database (str):
                Postgres database name. Defaults to
                ``pumpwood_crawler_apitube``.
            repository (str):
                Docker registry for app and worker images.
                Defaults to
                ``gcr.io/repositorio-geral-170012``.
            app_debug (str):
                Debug flag for the application. Accepts
                ``TRUE`` or ``FALSE``. Defaults to ``FALSE``.
            app_replicas (int):
                Number of app pod replicas. Defaults to ``1``.
            app_timeout (int):
                Request timeout in seconds for the app.
                Defaults to ``300``.
            app_workers (int):
                Number of Granian workers for the app. Defaults
                to ``10``.
            app_limits_memory (str):
                Memory limit for app pods. Defaults to
                ``4Gi``.
            app_limits_cpu (str):
                CPU limit for app pods. Defaults to ``3000m``.
            app_requests_memory (str):
                Memory request for app pods. Defaults to
                ``1Gi``.
            app_requests_cpu (str):
                CPU request for app pods. Defaults to
                ``500m``.
            worker_debug (str):
                Debug flag for the worker. Accepts ``TRUE`` or
                ``FALSE``. Defaults to ``FALSE``.
            worker_replicas (int):
                News worker pod count. Defaults to ``1``.
            worker_limits_memory (str):
                Memory limit for worker pods. Defaults to
                ``4Gi``.
            worker_limits_cpu (str):
                CPU limit for worker pods. Defaults to
                ``2000m``.
            worker_requests_memory (str):
                Memory request for worker pods. Defaults to
                ``20Mi``.
            worker_requests_cpu (str):
                CPU request for worker pods. Defaults to
                ``1m``.
        """
        self.repository = repository.rstrip("/")

        # Database
        self._db_password = base64.b64encode(
            db_password.encode()).decode()
        self.db_username = db_username
        self.db_host = db_host
        self.db_port = db_port
        self.db_database = db_database

        # Microservice
        self._microservice_password = base64.b64encode(
            microservice_password.encode()).decode()

        self._api_tube_access_token = base64.b64encode(
            api_tube_access_token.encode()).decode()

        # App
        self.app_version = app_version
        self.app_debug = app_debug
        self.app_replicas = app_replicas
        self.app_timeout = app_timeout
        self.app_workers = app_workers
        self.app_limits_memory = app_limits_memory
        self.app_limits_cpu = app_limits_cpu
        self.app_requests_memory = app_requests_memory
        self.app_requests_cpu = app_requests_cpu

        # Worker
        self.worker_version = worker_version
        self.worker_debug = worker_debug
        self.worker_replicas = worker_replicas
        self.worker_limits_memory = worker_limits_memory
        self.worker_limits_cpu = worker_limits_cpu
        self.worker_requests_memory = worker_requests_memory
        self.worker_requests_cpu = worker_requests_cpu

    def create_deployment_file(self) -> list[PumpwoodDeploy]:
        """Build Kubernetes manifests for Crawler APITube.

        Returns:
            list[PumpwoodDeploy]:
                Secret ``pumpwood_crawler_apitube__secrets``,
                app deploy ``pumpwood_crawler_apitube__deploy``,
                worker ``pumpwood_crawler_apitube__worker``.
        """
        secrets_text_formated = secrets.format(
            db_password=self._db_password,
            microservice_password=self._microservice_password,
            api_tube_access_token=self._api_tube_access_token)

        app_deployment_frmtd = app_deployment.format(
            repository=self.repository,
            version=self.app_version,
            replicas=self.app_replicas,
            requests_memory=self.app_requests_memory,
            requests_cpu=self.app_requests_cpu,
            limits_cpu=self.app_limits_cpu,
            limits_memory=self.app_limits_memory,
            workers_timeout=self.app_timeout,
            n_workers=self.app_workers,
            debug=self.app_debug,
            db_username=self.db_username,
            db_host=self.db_host,
            db_port=self.db_port,
            db_database=self.db_database)

        worker_frmtd = worker_deployment.format(
            repository=self.repository,
            version=self.worker_version,
            db_username=self.db_username,
            db_host=self.db_host,
            db_port=self.db_port,
            db_database=self.db_database,
            replicas=self.worker_replicas,
            requests_memory=self.worker_requests_memory,
            requests_cpu=self.worker_requests_cpu,
            limits_cpu=self.worker_limits_cpu,
            limits_memory=self.worker_limits_memory,
            debug=self.worker_debug)

        return [
            PumpwoodDeploySecret(
                name='pumpwood_crawler_apitube__secrets',
                content=secrets_text_formated),
            PumpwoodDeployDeployment(
                name='pumpwood_crawler_apitube__deploy',
                content=app_deployment_frmtd),
            PumpwoodDeployDeployment(
                name='pumpwood_crawler_apitube__worker',
                content=worker_frmtd)]
