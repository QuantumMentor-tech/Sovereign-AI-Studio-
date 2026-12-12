# Privacy and Redaction Policy

- Central redaction service rejects or redacts secret tokens, authorization headers, private keys, local filesystem paths, and forbidden content keys (`prompt_text`, `response_text`, `reasoning_content`, `api_key`, etc.) before persistence.
