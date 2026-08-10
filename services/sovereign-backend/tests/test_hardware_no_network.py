"""Hardware no-network tests — Step 31."""
import pytest


def test_probe_runner_does_not_import_http():
    """Probe runner must not import http, requests, or urllib."""
    import sovereign_backend.hardware.probe_runner as pr
    src = open(pr.__file__).read()
    assert "import http" not in src
    assert "import requests" not in src
    assert "import urllib" not in src
    assert "socket.connect" not in src


def test_hardware_models_no_network_imports():
    """Hardware models must not import network libraries."""
    import sovereign_backend.hardware.models as hm
    src = open(hm.__file__).read()
    assert "import requests" not in src
    assert "import http" not in src
    assert "import socket" not in src


def test_hardware_service_no_network_imports():
    """Hardware service must not import requests or external HTTP."""
    import sovereign_backend.hardware.service as hs
    src = open(hs.__file__).read()
    assert "import requests" not in src
    assert "import urllib.request" not in src


def test_normalization_no_network():
    import sovereign_backend.hardware.normalization as hn
    src = open(hn.__file__).read()
    assert "import requests" not in src
    assert "socket" not in src


def test_accelerators_no_network():
    """Accelerator modules must not import network libraries."""
    import sovereign_backend.hardware.accelerators.nvidia as nv
    import sovereign_backend.hardware.accelerators.amd as amd
    import sovereign_backend.hardware.accelerators.apple as apple
    for mod in (nv, amd, apple):
        src = open(mod.__file__).read()
        assert "import requests" not in src, f"{mod.__file__} imports requests"
        assert "import urllib.request" not in src
        assert "socket.connect" not in src


def test_privacy_no_network():
    import sovereign_backend.hardware.privacy as priv
    src = open(priv.__file__).read()
    assert "import requests" not in src
    assert "socket" not in src
