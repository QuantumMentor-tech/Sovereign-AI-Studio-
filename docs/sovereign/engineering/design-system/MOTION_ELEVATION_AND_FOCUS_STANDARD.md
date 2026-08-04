# Motion, Elevation, and Focus Standard

> **Status:** Phase 3 Step 15

---

## Motion

**Duration scale:** instant (0ms) → fast (100ms) → normal (160ms) → moderate (220ms) → slow (320ms)

**Rules:**
- Sidebar width transition: `--sov-duration-moderate`
- Navigation hover: `--sov-duration-fast`
- Focus feedback: immediate (no transition)
- No infinite animations
- No pulsing static states
- No large background gradient animations

**Reduced motion:** When `prefers-reduced-motion: reduce` is active, all `--sov-duration-*` variables resolve to `0ms` and easing resolves to `step-end`. Application CSS also disables nonessential transitions via `@media (prefers-reduced-motion: reduce)`.

## Elevation

Dark-theme elevation uses transparent black shadows rather than colored glows.

| Level | Use |
|---|---|
| `--sov-shadow-none` | Flat elements |
| `--sov-shadow-low` | Subtle separation |
| `--sov-shadow-medium` | Panels, sidebar |
| `--sov-shadow-high` | Menus, dialogs (Step 16) |
| `--sov-shadow-focus` | Focus ring compound shadow |
| `--sov-shadow-accent-soft` | Selected/active accent glow (restrained) |

## Focus

- Two-pixel ring: `0 0 0 2px var(--sov-color-focus-ring)`
- Offset: `0 0 0 4px var(--sov-color-focus-ring-offset)`
- Applied via `:focus-visible` in `dark.css`
- Visible on all surfaces
- Not dependent solely on box-shadow for high-contrast mode compatibility
- Never removed without replacement
