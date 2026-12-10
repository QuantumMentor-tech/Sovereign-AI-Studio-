# Gemini Provider Architecture

`GoogleGeminiProviderAdapter` implements `BaseProviderAdapter` and registers in `build_default_provider_registry()`.
All wire formats, endpoint paths, and header construction are isolated inside `providers/gemini/transport.py` and `providers/gemini/message_mapping.py` / `parameter_mapping.py`.
