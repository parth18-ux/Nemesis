import pytest

from di3 import jobs


@pytest.fixture(autouse=True, scope='session')
def _runs_db(tmp_path_factory):
    """Tests never write to the real run store in var/."""
    old = jobs.RUNS; jobs.RUNS = tmp_path_factory.mktemp('var') / 'runs.db'; yield; jobs.RUNS = old
