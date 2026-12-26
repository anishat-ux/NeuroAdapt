"""Task 1 smoke test: the package imports and the test runner works."""


def test_package_imports():
    import neuroadapt_model

    assert neuroadapt_model.__version__
