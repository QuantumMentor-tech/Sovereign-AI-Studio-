# Design Token Architecture

> **Status:** Phase 3 Step 15

---

## Package Architecture

```
Primitive Tokens (internal)
       ↓
Semantic Tokens (--sov-color-*, etc.)
       ↓
Dark Theme (data-theme="dark")
       ↓
Desktop Application Styles
       ↓
Future Reusable Components (Step 16)
```

## Token Prefix

All tokens use `--sov-` to avoid conflicts with browser defaults and other libraries.

## CSS Loading Order

1. Primitives → Typography → Spacing → Sizing → Radius → Borders → Elevation → Motion → Layers → Opacity
2. Semantic tokens
3. Dark theme
4. Brand rules
5. Desktop reset (global.css)
6. Desktop layout styles

## Source of Truth Policy

- `packages/design-system/src/tokens/design-tokens.json` — machine-readable catalog
- `packages/design-system/src/tokens/semantic.css` — CSS runtime implementation
- Application CSS may ONLY use `--sov-*` semantic tokens
- Primitive `--sov-prim-*` names must NOT appear in application or component CSS

## Token JSON and CSS Synchronization

A test (`design-token-contract.test.ts`) verifies every JSON-cataloged token appears in CSS.

## Breaking Changes

A breaking token change (rename, remove, revalue a semantic token) requires:
1. A new token name for the new value
2. Deprecation comment on the old name
3. Update to design-tokens.json
4. Update to consuming CSS
5. Documented migration in CHANGELOG
