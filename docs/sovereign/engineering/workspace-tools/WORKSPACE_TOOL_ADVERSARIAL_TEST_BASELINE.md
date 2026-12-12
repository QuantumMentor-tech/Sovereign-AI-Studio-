# Adversarial Path Test Baseline

`services/sovereign-backend/tests/test_workspace_tools_step52.py` verifies rejection of `../`, `%2e%2e`, mixed separators, Windows/POSIX absolute paths, UNC paths, `file://`, alternate data streams (`:`), NUL bytes, Windows reserved names (`CON`, `NUL`, `COM1`), trailing spaces/dots, and confusable Unicode separators.
