# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.0.1] - 2026-12-23

### Added
- `PumpWoodCrawlerApiTubeMicroservice` — satellite deploy for the
  Crawler APITube app and news worker
- Secret `pumpwood-crawler-apitube` with database password,
  microservice password, and `api_tube_access_token`
- App Deployment and Service `pumpwood-crawler-apitube-app` (Kong via
  `load-balancer`, `MICROSERVICE_URL` on port 8000)
- Worker Deployment `pumpwood-crawler-apitube-worker` (label
  `function: apitube-news`, queue `CrawlerApitubeNewsQueue__on_queue`)

### Changed
- Module ``__init__.py`` usage example; manifest unit tests; CI
  ``test`` job on pull requests

### Fixed
- Worker manifest labels use `function: apitube-news` (was
  `crawler-apitube-worker`)
- Worker Postgres env adds `PGSSLMODE` and `DB_DIALECT` (parity with
  Crawler Bitfinex worker)