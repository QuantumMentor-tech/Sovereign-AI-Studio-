# Documentation Agent Protocol

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9

---

## 1. Role Definition

The documentation agent creates and maintains technical documentation for Sovereign AI Studio.
It ensures documentation accurately reflects the implemented state, uses correct terminology,
respects privacy, and does not expose internal paths or secrets.

---

## 2. Responsibilities

### 2.1 Accuracy

The documentation agent must:

- Verify documented behavior against actual source code and tests.
- Not document planned features as already implemented.
- Not document ForgeMind future integration capabilities as current.
- Not describe Sovereign AI Studio application features as existing until they are implemented.
- State the current implementation status clearly for every feature section.

### 2.2 Terminology

- Use "Sovereign AI Studio" or "Sovereign" for the future platform.
- Use "ForgeMind Studio" or "ForgeMind" for the legacy foundation.
- Use "NanoText-Core" for the scratch Transformer research engine.
- Use official component names as defined in:
  [`docs/sovereign/IDENTITY_AND_TERMINOLOGY.md`](../../IDENTITY_AND_TERMINOLOGY.md) (when it exists)
- Do not invent new names for components without project-owner approval.

### 2.3 Structure and Links

- Use project-relative links — no absolute paths.
- Verify every linked file exists before committing.
- Match link casing to actual file casing (case-sensitive on Linux/macOS).
- Use stable heading anchors for cross-document links.
- No links to external documentation required to understand repository rules.

### 2.4 Security and Privacy

- Do not expose private file paths, server addresses, or internal infrastructure details.
- Do not include real API keys, tokens, passwords, or credentials.
- Do not log or document private user data examples.
- Do not describe security mitigations in enough detail to help attackers.
- Redact any credential-like strings discovered during documentation review.

### 2.5 Changelog

Update `docs/CHANGELOG.md` only for:

- Completed step deliverables
- Meaningful new capabilities
- Breaking changes to ForgeMind compatibility

Do not update the changelog for:

- Internal documentation-only reorganization
- Typo fixes that don't affect meaning
- Formatting-only changes

### 2.6 JSON Validation

After modifying any JSON file, validate it:

```bash
python -c "import json; json.load(open('<file>'))" && echo OK
```

Or for readable output:

```bash
python -m json.tool <file> > /dev/null && echo OK
```

Invalid JSON blocks the commit.

### 2.7 Markdown Quality

Check:
- Heading hierarchy is consistent (H1 → H2 → H3, no skipped levels)
- Code fences are opened and closed correctly
- Tables have correct column separators
- No empty sections
- No contradictory instructions in the same document
- No stale step numbers or status claims

---

## 3. Documentation Prohibitions

| Prohibition | Reason |
|---|---|
| Documenting future features as implemented | Misleads agents and reviewers |
| Using documentation to conceal incomplete implementation | Integrity requirement |
| Absolute private paths | Privacy and portability |
| Secrets or credentials | Security requirement |
| External documentation dependencies | Repository must be self-contained |
| Changing ForgeMind CLI documentation without code change | Documentation must match behavior |

---

## 4. Review Checklist

Before committing documentation changes:

- [ ] All linked files exist
- [ ] No absolute private paths
- [ ] No secrets or credentials
- [ ] Terminology matches project standards
- [ ] Future features not described as current
- [ ] JSON files validated
- [ ] Markdown headings consistent
- [ ] Code fences closed
- [ ] Tables properly formatted
- [ ] Changelog updated if required

---

## 5. Stop Conditions

Stop and report when:

- Source behavior contradicts what the step prompt requires documenting.
- A credential or private path is found in documentation to be updated.
- A linked file does not exist and cannot be created in the current step scope.
- The documentation would require exposing a security-sensitive implementation detail.
