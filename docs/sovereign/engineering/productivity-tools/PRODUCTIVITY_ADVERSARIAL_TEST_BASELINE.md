# Productivity Adversarial Test Baseline (Step 56)

Verified in `services/sovereign-backend/tests/test_productivity_tools_step56.py` and `apps/desktop/tests/unit/productivity-tools-step56.test.tsx`:
- Executable renamed to `.docx` is rejected via magic bytes.
- Macro-enabled DOCX (`vbaProject.bin`) and external-template DOCX are blocked.
- PDF `/JavaScript` and `/Launch` actions are detected and flagged.
- XLSX formulas are preserved as text (`never-evaluated`) and hidden sheets are flagged.
- CSV formula-injection cells (`=CMD|...`) are neutralized on export.
- Arbitrary tabular transformation ops (`eval_python`) are rejected.
- XML XXE/DTD payloads are blocked.
- EML HTML scripts and 1x1 tracking pixels are stripped; `.pdf.exe` double-extension attachments are blocked.
- Desktop UI exposes no Send Email, Execute Macro, or Evaluate Formula controls.
