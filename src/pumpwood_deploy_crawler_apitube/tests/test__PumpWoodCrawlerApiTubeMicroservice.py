"""Tests for Crawler APITube deployment manifests."""
import unittest
from pumpwood_deploy.type import (
    PumpwoodDeployDeployment, PumpwoodDeploySecret)
from pumpwood_deploy_crawler_apitube.deploy import (
    PumpWoodCrawlerApiTubeMicroservice)


class TestPumpWoodCrawlerApiTubeMicroservice(unittest.TestCase):
    """Validate generated Crawler APITube manifests."""

    def test__create_files(self):
        """Ensure secrets, app, and worker manifests render."""
        deploy_obj = PumpWoodCrawlerApiTubeMicroservice(
            app_version="1.0.0",
            worker_version="1.0.0",
            api_tube_access_token="test-key",
            microservice_password="xxxx",
            db_password="yyyy")
        results = deploy_obj.create_deployment_file()
        self.assertEqual(len(results), 3)
        names = [r.name for r in results]
        self.assertEqual(
            names,
            [
                'pumpwood_crawler_apitube__secrets',
                'pumpwood_crawler_apitube__deploy',
                'pumpwood_crawler_apitube__worker',
            ])
        self.assertIsInstance(results[0], PumpwoodDeploySecret)
        self.assertIsInstance(results[1], PumpwoodDeployDeployment)
        self.assertIn('pumpwood-crawler-apitube', results[0].content)
        self.assertIn('function: apitube-news', results[2].content)
        self.assertIn('APITUBE_API_KEY', results[2].content)