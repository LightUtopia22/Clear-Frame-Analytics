"""Lightweight Streamlit fallback for running component tests without a UI server."""
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    import streamlit  # noqa: F401
except ImportError:
    stub = types.ModuleType('streamlit')
    stub.session_state = {}
    stub.secrets = {}
    sys.modules['streamlit'] = stub

try:
    import openai  # noqa: F401
except ImportError:
    stub_openai = types.ModuleType('openai')
    class OpenAI:
        def __init__(self, *args, **kwargs):
            raise RuntimeError('Live API calls are not used by these tests')
    stub_openai.OpenAI = OpenAI
    sys.modules['openai'] = stub_openai
