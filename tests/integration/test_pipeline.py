import pytest
pytestmark = pytest.mark.integration

def test_docker_pipeline_requires_explicit_execution():
    pytest.skip("Exécuter avec pytest -m integration après docker compose up -d")

