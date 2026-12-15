# Memory Conflict Resolution

When two approved items of the same `memory_type` diverge, an `unresolved` conflict record is created and both conflicting items are excluded from context until resolved (`keep-newer`, `keep-older`, `keep-both-with-context`, `user-resolved`, `invalidated`).
