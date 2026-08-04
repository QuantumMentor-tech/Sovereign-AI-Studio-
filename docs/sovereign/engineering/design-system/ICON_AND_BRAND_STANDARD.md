# Icon and Brand Standard

> **Status:** Phase 3 Step 15

---

## Icons

All navigation icons are local inline SVG components in `apps/desktop/src/renderer/icons/navigation-icons.tsx`. No external icon library is used.

**Rules:**
- All icons use `currentColor` for stroke/fill
- Consistent 24×24 viewBox
- Consistent 1.5px stroke-width
- Decorative SVGs marked `aria-hidden="true"` where context provides the label
- No hardcoded black (`#000`) or white (`#fff`) fills
- Icons visible on all dark surfaces

## Icon Color Roles

| Token | Use |
|---|---|
| `--sov-color-icon-default` | Standard nav icon |
| `--sov-color-icon-active` | Active nav icon |
| `--sov-color-icon-muted` | Secondary / group label icon |
| `--sov-color-icon-success/warning/danger` | Status icons |

## Brand Mark

**Temporary implementation mark** — styled monogram "S" with gradient background defined by `--sov-brand-mark-bg`.

See: `packages/design-system/src/brand/BRAND_ASSET_POLICY.md`

**Future asset integration:** When the project owner approves an official logo, it must be placed in `packages/design-system/src/brand/assets/` with documented origin and license.

## Prohibited

- External font downloads
- External image URLs
- External icon CDN references
- Claiming the temporary mark is final
- `™`, `®`, or `©` symbols on the temporary mark
