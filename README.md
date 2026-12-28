# pumpwood-deploy-crawler-apitube

Satellite deploy package for the **Pumpwood Crawler APITube**
microservice on Kubernetes. It generates manifests for the API
application, the news RabbitMQ worker, and crawler secrets — then
hands them to
[`pumpwood-deploy`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy)
for apply.

Developed by [Murabei Data Science](https://murabei.com). BSD-3-Clause.

<p align="center" width="60%">
  <img src="static_doc/sitelogo-horizontal.png" /> <br>

  <a href="https://en.wikipedia.org/wiki/Cecropia">
    Pumpwood is a native Brazilian tree
  </a> with a symbiotic relation to ants (Murabei)
</p>

---

## Objective and motivation

This package deploys the Crawler APITube app and its news-fetch
worker onto a Pumpwood Kubernetes cluster.

### Why this exists
Queue CRUD lives in the API image; APITube fetch and ETL live in
the worker image. The cluster needs one app Service and one worker
Deployment that consume
`CrawlerApitubeNewsQueue__on_queue`.

### How it is used
A cluster deploy script imports
`PumpWoodCrawlerApiTubeMicroservice` and calls
`DeployPumpWood.add_microservice`. PgBouncer is added in that same
script via `PGBouncerDatabase` from `pumpwood-deploy`.

### Scope
**In scope:** Secret, app Deployment + Service, news worker
(Deployment label `function: apitube-news`).

**Out of scope:** Postgres, PgBouncer, Kong, Auth, Datalake,
Complex Datalake, Graph Datalake, Models LLM, and the database
itself.

---

## What it deploys

| Manifest | Kubernetes resources |
|----------|----------------------|
| `pumpwood_crawler_apitube__secrets` | Secret `pumpwood-crawler-apitube` |
| `pumpwood_crawler_apitube__deploy` | Deployment + Service `pumpwood-crawler-apitube-app` |
| `pumpwood_crawler_apitube__worker` | Deployment `pumpwood-crawler-apitube-worker` |

```mermaid
flowchart LR
    subgraph pkg [pumpwood-deploy-crawler-apitube]
        A[PumpWoodCrawlerApiTubeMicroservice]
    end
    subgraph core [pumpwood-deploy]
        B[DeployPumpWood]
    end
    subgraph cluster [Cluster]
        S[crawler Secret]
        APP[crawler-apitube-app]
        W[news worker]
        RMQ[rabbitmq-main]
        LB[load-balancer Kong]
    end
    A --> B
    B --> S
    B --> APP
    B --> W
    APP --> RMQ
    RMQ --> W
    APP --> LB
    W --> LB
```

App and worker reach Auth and other microservices through the
cluster Service `load-balancer` (Kong proxy on port `8000`; admin
API on `8001` for `API_GATEWAY_URL` on the app).

---

## Prerequisites

This package does **not** stand alone. Before crawler pods can start,
the cluster must already provide:

| Resource | Provided by |
|----------|-------------|
| `storage` ConfigMap | `StandardMicroservices` in `pumpwood-deploy` |
| `general-secrets` | `StandardMicroservices` |
| `rabbitmq-main-secrets` | `StandardMicroservices` |
| Storage keys (GCP / Azure / AWS) | `DeployPumpWood` storage config |
| Postgres for crawler | `PGBouncerDatabase` in the cluster script |
| Auth | [`pumpwood-deploy-auth`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy-auth) |
| Datalake | [`pumpwood-deploy-datalake`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy-datalake) |

Storage bucket name and type are read from the cluster `storage`
ConfigMap — they are **not** passed to
`PumpWoodCrawlerApiTubeMicroservice`.

The database named in `db_database` must already exist on the
external Postgres. `PGBouncerDatabase` only pools connections.

Register the Auth microservice users `microservice--crawler-apitube`
and `microservice--crawler-apitube__nologin` before traffic hits the
app.

The worker queue name is fixed in the worker image as
`CrawlerApitubeNewsQueue__on_queue`.

---

## Installation

```bash
pip install pumpwood-deploy-crawler-apitube
```

Requires `pumpwood-deploy`.

For local development in this monorepo:

```bash
pip install -e path/to/pumpwood-deploy
pip install -e deploy/uat/deploy/satellites/pumpwood-deploy-crawler-apitube
```

---

## Quick start

```python
import os
import simplejson as json
from dotenv import load_dotenv
from pumpwood_deploy.deploy import DeployPumpWood
from pumpwood_deploy.microservices.postgres.deploy import (
    PGBouncerDatabase)
from pumpwood_deploy_crawler_apitube import (
    PumpWoodCrawlerApiTubeMicroservice)

with open("secrets/production.json", "r") as file:
    secrets = json.loads(file.read())
load_dotenv()

deploy.add_microservice(
    PGBouncerDatabase(
        name="pgbouncer-pumpwood-crawler-apitube",
        postgres_database="pumpwood_crawler_apitube",
        postgres_secret="postgres-general",
        postgres_host=POSTGRES_HOST,
    ))

deploy.add_microservice(
    PumpWoodCrawlerApiTubeMicroservice(
        app_version=os.getenv("PUMPWOOD_CRAWLER_APITUBE_APP"),
        worker_version=os.getenv(
            "PUMPWOOD_CRAWLER_APITUBE_WORKER"),
        repository="my-registry.example.com",
        db_host="pgbouncer-pumpwood-crawler-apitube",
        db_database="pumpwood_crawler_apitube",
        db_password=secrets["postgres_password"],
        microservice_password=secrets[
            "microservice--crawler-apitube"],
        api_tube_access_token=secrets["api_tube_access_token"],
        app_replicas=1,
        app_debug="FALSE",
        worker_replicas=1,
    ))

deploy.create_deploy_files()
deploy.deploy_microservices()
```

### Environment variables

```bash
PUMPWOOD_CRAWLER_APITUBE_APP=0.0.25
PUMPWOOD_CRAWLER_APITUBE_WORKER=0.0.13
```

If the rendered manifest matches what is already on the cluster,
`kubectl apply` produces no changes — safe for rolling image updates.

---

## Configuration reference

### Required

| Parameter | Description |
|-----------|-------------|
| `app_version` | Image tag for `pumpwood-crawler-apitube-app` |
| `worker_version` | Image tag for `pumpwood-crawler-apitube-worker` |

Workers need a non-empty `api_tube_access_token` to call APITube
(stored in Secret `pumpwood-crawler-apitube`, env `APITUBE_API_KEY` on
the worker).

### Database

| Parameter | Default | Description |
|-----------|---------|-------------|
| `db_host` | `postgres-pumpwood-crawler-apitube` | Postgres host (PgBouncer in prod) |
| `db_port` | `5432` | Postgres port |
| `db_database` | `pumpwood_crawler_apitube` | Database name |
| `db_username` | `pumpwood` | Database user |
| `db_password` | `pumpwood` | Database password |
| `microservice_password` | `microservice--crawler-apitube` | Service user password |
| `api_tube_access_token` | `""` | APITube API key |
| `repository` | GCR default | Docker registry for app and worker |

### Application

| Parameter | Default | Description |
|-----------|---------|-------------|
| `app_replicas` | `1` | Number of app pods |
| `app_debug` | `FALSE` | Debug flag |
| `app_workers` | `10` | Granian workers (`GRANIAN_WORKERS`) |
| `app_timeout` | `300` | Request timeout (seconds) |
| `app_limits_memory` | `4Gi` | Memory limit |
| `app_limits_cpu` | `3000m` | CPU limit |
| `app_requests_memory` | `1Gi` | Memory request |
| `app_requests_cpu` | `500m` | CPU request |

### Worker

Queue: `CrawlerApitubeNewsQueue__on_queue` (hardcoded in the worker
image). Manifest env `APITUBE__NEWS_PER_PAGE` and `APITUBE__MAX_PAGES`
are set in `deploy__worker.yml`.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `worker_replicas` | `1` | Worker pod count |
| `worker_debug` | `FALSE` | Worker debug flag |
| `worker_limits_memory` | `4Gi` | Worker memory limit |
| `worker_limits_cpu` | `2000m` | Worker CPU limit |
| `worker_requests_memory` | `20Mi` | Worker memory request |
| `worker_requests_cpu` | `1m` | Worker CPU request |

---

## Health check

The app Deployment exposes a readiness probe at:

```
GET /health-check/pumpwood-crawler-apitube-app/  (port 5000)
```

Use this path for ingress and load balancer health checks.

---

## Related packages

| Package | Role |
|---------|------|
| [`pumpwood-deploy`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy) | Orchestrator, Kong, RabbitMQ, Postgres |
| [`pumpwood-deploy-auth`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy-auth) | Authorization microservice |
| [`pumpwood-deploy-datalake`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy-datalake) | Datalake app and dataloader |
| [`pumpwood-deploy-crawler-bigdata`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy-crawler-bigdata) | Sister crawler satellite |

---

## Development

```bash
pip install -e ../pumpwood-deploy
pip install -e .

ruff check src/
```

---

## License

BSD-3-Clause — see [LICENSE](LICENSE).