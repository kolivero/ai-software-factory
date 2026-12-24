from importlib.metadata import version

import factory


def test_package_is_installed_and_documented() -> None:
    assert version("ai-software-factory")
    assert factory.__doc__
