"""Discovery no-network and no-weight-loading tests — Step 32."""
import pytest


def test_detectors_no_network_imports():
    """No detector imports requests, urllib, or http client libraries."""
    import inspect
    import sovereign_backend.model_discovery.detectors.gguf as gguf
    import sovereign_backend.model_discovery.detectors.safetensors as st
    import sovereign_backend.model_discovery.detectors.transformers as tf
    import sovereign_backend.model_discovery.detectors.pytorch as pt
    import sovereign_backend.model_discovery.detectors.onnx as onnx
    for mod in (gguf, st, tf, pt, onnx):
        src = inspect.getsource(mod)
        assert "import requests" not in src, f"{mod.__name__} imports requests"
        assert "import urllib" not in src, f"{mod.__name__} imports urllib"
        assert "import http.client" not in src
        assert "socket.connect" not in src


def test_no_torch_in_detectors():
    """No detector calls torch.load (import check)."""
    import inspect
    import sovereign_backend.model_discovery.detectors.pytorch as pt
    src = inspect.getsource(pt)
    assert "import torch" not in src
    # Ensure torch.load doesn't appear as an actual function call in code
    # Strip docstrings and comments and check for call patterns
    assert "torch.load(" not in src


def test_no_huggingface_in_transformers_detector():
    """Transformers detector must not call HuggingFace APIs."""
    import inspect
    import sovereign_backend.model_discovery.detectors.transformers as tf
    src = inspect.getsource(tf)
    assert "import requests" not in src
    assert "hf_hub_download(" not in src
    assert "from_pretrained(" not in src
    assert "snapshot_download(" not in src


def test_no_unpickle_in_pytorch_detector():
    """PyTorch detector must never unpickle."""
    import inspect
    import sovereign_backend.model_discovery.detectors.pytorch as pt
    src = inspect.getsource(pt)
    assert "import torch" not in src
    assert "import pickle" not in src
    assert "pickle.load(" not in src
    assert "torch.load(" not in src


def test_scanner_no_external_network():
    """Scanner must not import network libraries."""
    import inspect
    import sovereign_backend.model_discovery.scanner as sc
    src = inspect.getsource(sc)
    assert "import requests" not in src
    assert "import socket" not in src
    assert "http.client" not in src


def test_discovery_task_no_network():
    import inspect
    import sovereign_backend.tasks.model_discovery as dm
    src = inspect.getsource(dm)
    assert "import requests" not in src
    assert "urllib.request" not in src


def test_no_forgemind_in_discovery():
    """Discovery must never import ForgeMind."""
    import inspect
    import sovereign_backend.model_discovery.service as svc
    src = inspect.getsource(svc)
    assert "forgemind" not in src.lower()
    assert "import main" not in src
    assert "from main" not in src
