# Resource Observation Security Policy

## Owned-Process-Only Monitoring
- **Windows**: `ctypes` Win32 `GetProcessMemoryInfo` / `OpenProcess` on owned PID or current process; `GlobalMemoryStatusEx` for available memory. Never uses WMI, PowerShell, or process enumeration.
- **Linux**: Bounded reads (`<= 16 KiB`) of `/proc/<owned-pid>/status` and `/proc/<owned-pid>/statm`. Never enumerates `/proc`.
- **macOS**: `resource.getrusage(RUSAGE_SELF)` or fixed `ps -o rss= -p <owned-pid>` without shell.
- **Accelerator**: Trusted installed PyTorch CUDA API or runtime-reported metrics only; never polls arbitrary driver APIs or reads GPU UUIDs.

## Polling & Cleanup
- Interval: `250 ms`
- Max retained samples per metric: `4,800`
- Only peak, median, sample count, confidence, and warning codes are persisted.
- Observer threads are joined cleanly on completion, cancellation, timeout, or failure.
