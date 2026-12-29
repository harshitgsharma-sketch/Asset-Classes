import os, sys, tempfile, shutil
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import engine_harness as H  # noqa: E402


@pytest.fixture(scope='session')
def frozen_models():
    """A temp copy of the frozen models/ with every engine already run on it (run_models.sh order)."""
    tmp = tempfile.mkdtemp(prefix='board-golden-')
    H.unpack(tmp)
    H.run_all(tmp)
    yield tmp
    shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture(scope='session')
def frozen_inputs():
    """A temp copy of the frozen models/ before any engine runs (for unit tests that import engines)."""
    tmp = tempfile.mkdtemp(prefix='board-inputs-')
    H.unpack(tmp)
    yield tmp
    shutil.rmtree(tmp, ignore_errors=True)
