# Hardware Capability Detection

**Phase 6 Step 31**

## Overview

Step 31 adds a privacy-preserving, cross-platform hardware capability detection system. It detects CPU, memory, storage, and optional GPU/accelerator hardware and provides a normalized advisory snapshot for future local model runtime planning.

## Key Properties

- **No hardware fingerprint** — snapshot_revision is monotonic in-process, not device identity
- **No serial numbers** — never collected at any layer
- **No hostname** — never included in any response
- **No username** — never included
- **No persistent storage** — snapshots are memory-only, cleared on restart
- **No external network** — no upload, no telemetry
- **No administrator privileges** — all probes use standard user permissions
- **Bounded subprocess probes** — allowlist-only, fixed args, 2-second timeout, shell=False

## Architecture

```
Renderer          → window.sovereign.hardware.get() / .refresh()
Preload           → IPC channels only (hardware:get, hardware:refresh)
Electron Main     → BackendHardwareClient → Backend HTTP
Python Backend    → HardwareService → Platform adapters → Accelerator probes
Cache             → Memory-only, 60s TTL, cleared on shutdown
```

## Detection Scope

| Component | Source | Confidence |
|-----------|--------|------------|
| CPU architecture | platform.machine() | reported |
| Logical cores | os.cpu_count() | reported |
| Physical cores | psutil / /proc/cpuinfo | reported/inferred |
| Total memory | /proc/meminfo / sysctl / ctypes | verified/reported |
| Storage free | shutil.disk_usage | verified |
| NVIDIA GPU | nvidia-smi fixed query | reported |
| AMD GPU | rocminfo / rocm-smi | reported |
| Apple GPU | system_profiler JSON | reported |

## Runtime Readiness (Step 31)

```json
{
  "cpu_execution_possible": true,
  "accelerator_detected": false,
  "accelerator_runtime_verified": false,
  "model_runtime_installed": false,
  "local_inference_ready": false
}
```

`model_runtime_installed` and `local_inference_ready` are always `false` in Step 31. Future runtime steps will activate them.

## ⚠ Privacy Invariants

The system must never include in any response:
- hostname, username, machine_guid, serial, uuid (from hardware)
- mac_address, ip_address, mount_path, drive_letter
- data_directory path, environment variables

Synthetic session-local device IDs (`gpu-0`, `gpu-1`) are used in place of hardware UUIDs.
