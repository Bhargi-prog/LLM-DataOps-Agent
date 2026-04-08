import pytest
import sys
ret = pytest.main(["-v", "tests/"])
sys.exit(ret)
