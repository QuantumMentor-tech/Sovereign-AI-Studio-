# Document Security and Active Content Policy

- Magic-byte and ZIP-package inspection prevents extension spoofing (e.g. `MZ` executable renamed to `.docx`).
- `vbaProject.bin`, `embeddings/`, `activex/`, and external `attachedTemplate`/`oleObject` relationships are blocked with `ActiveContentBlockedError`.
- HTML `<script>` and `<form>` elements are stripped.
- PDFs are scanned for `/Encrypt`, `/JavaScript`, `/JS`, `/Launch`, `/OpenAction`, and `/EmbeddedFile`.
