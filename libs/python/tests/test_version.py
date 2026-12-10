import re
from importlib.metadata import version

import oi_common


def test_version_matches_installed_metadata() -> None:
    assert oi_common.__version__ == version("open-insurance-common")


def test_version_is_semver() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+", oi_common.__version__)
