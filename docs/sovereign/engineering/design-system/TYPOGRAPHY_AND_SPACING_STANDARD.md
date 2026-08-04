# Typography and Spacing Standard

> **Status:** Phase 3 Step 15

---

## System Font Strategy

No external font is downloaded. The font stack gracefully uses installed system fonts:

```
Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont,
"Segoe UI", Roboto, Helvetica, Arial, sans-serif
```

Monospace: `"SFMono-Regular", Consolas, "Liberation Mono", Menlo, "Courier New", monospace`

## Weight Scale

| Token | Value | Use |
|---|---|---|
| `--sov-font-weight-regular` | 400 | Body text |
| `--sov-font-weight-medium` | 500 | Labels, nav |
| `--sov-font-weight-semibold` | 600 | Headings, active nav |
| `--sov-font-weight-bold` | 700 | Brand mark, h1 |

## Size Scale

Sizes range from `--sov-font-size-100` (0.75rem / 12px) to `--sov-font-size-900` (2.5rem / 40px). Base is `--sov-font-size-400` at 1rem / 16px.

## Spacing Scale

4px base grid. `--sov-space-1` = 0.25rem (4px) through `--sov-space-24` = 6rem (96px). Use tokens instead of arbitrary margins and padding values.

## Layout Rhythm

- Compact controls: `--sov-space-2` to `--sov-space-3` padding
- Standard controls: `--sov-space-3` to `--sov-space-4` padding
- Page sections: `--sov-space-6` to `--sov-space-8` gaps
- Only 1px border-width values may remain as plain `1px`

## Prohibited

- Arbitrary pixel spacing values in application CSS (after migration)
- Letter-spacing on normal body text
- Very small text below `--sov-font-size-100` without documented justification
