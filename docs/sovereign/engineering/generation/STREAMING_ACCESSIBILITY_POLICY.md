# Streaming Accessibility Policy

**Phase 6, Step 36**

- Live-region announcements are emitted only for meaningful lifecycle milestones (queued/completed/cancelled/failed/reconnecting), never per raw token.
- `Stop Generation` has an explicit accessible label (`aria-label="Stop Generation"`) and visible `Cancelling…` state.
- Cancelled temporary output is textually badged `Not saved` with a keyboard-accessible Copy control.
- Auto-scroll pauses automatically when the user scrolls away from the bottom.
