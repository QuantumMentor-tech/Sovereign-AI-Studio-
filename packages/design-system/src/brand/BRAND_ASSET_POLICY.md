# Brand Asset Policy

> **Status:** Phase 3 Step 15
> **Mark type:** Temporary local SVG / text monogram

---

## Official Product Name

The full official name is **Sovereign AI Studio**.
The short name **Sovereign** may be used in constrained navigation areas.

Do not abbreviate to SAS, Studio, or AI Studio.

---

## Brand Mark Status

**No approved official logo asset exists in the repository at Step 15.**

The temporary implementation mark is a styled text monogram "S" generated in CSS/SVG within `product-mark.tsx`. It uses the approved `--sov-brand-mark-bg` gradient.

This temporary mark:
- Must not be claimed as the final trademark
- Must be replaced when the project owner approves an official visual asset
- Must remain readable at compact sidebar size

---

## Future Asset Integration Requirements

When the project owner approves an official logo asset:

1. The asset must be created by an authorized designer.
2. It must be stored in `packages/design-system/src/brand/assets/`.
3. Its origin, creator, and license must be documented.
4. It must contain no embedded private metadata.
5. It must remain readable at the minimum mark size (32×32px).
6. `product-mark.tsx` must be updated to use the approved asset.

---

## Prohibited Actions

- Do not download logos from the internet
- Do not generate logos through an external API or AI image service
- Do not claim the temporary monogram is the final trademark
- Do not use external image URLs in any renderer file
