# Memory Sensitivity and Redaction

`scan_memory_text()` blocks API keys, passwords, private keys, hidden chain-of-thought (`<think>`, `reasoning_content`), and raw private filesystem paths (`C:\Users\...`, `/Users/...`, `/home/...`) from entering candidates, approved items, or summaries.
