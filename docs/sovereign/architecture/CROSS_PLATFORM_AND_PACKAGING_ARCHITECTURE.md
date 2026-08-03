# Cross-Platform and Packaging Architecture

> **Status:** Blueprint — Phase 1 Step 5

---

## 1. Supported Platforms

| Platform | Desktop App | Python Backend | Local Models | OS Credential Store |
|---|---|---|---|---|
| Windows 10/11 | Yes | Yes | CUDA + CPU | Windows Credential Manager |
| macOS 12+ | Yes | Yes | MPS + CPU | Keychain |
| Linux (major distros) | Yes | Yes | CUDA + CPU | libsecret / Secret Service |

---

## 2. Platform Differences

### 2.1 Process Spawning

| Aspect | Windows | macOS | Linux |
|---|---|---|---|
| Backend launch | `python.exe` subprocess | `python3` subprocess | `python3` subprocess |
| Process termination | `taskkill /F /PID` or `process.kill()` | `process.kill('SIGTERM')` | `process.kill('SIGTERM')` |
| Worker isolation | Job objects for resource limits | Process groups | cgroups / process groups |
| PATH resolution | `PATH` environment variable | `PATH` + shell profile | `PATH` |

### 2.2 Path Handling

All paths use `pathlib.Path` in Python and `path.join()` in Node.js/TypeScript. No hardcoded
separators. Platform-specific base paths are resolved via platform adapters:

| Data | Windows | macOS | Linux |
|---|---|---|---|
| App data | `%APPDATA%\SovereignAIStudio` | `~/Library/Application Support/SovereignAIStudio` | `~/.config/sovereign-ai-studio` |
| Models | `%LOCALAPPDATA%\SovereignAIStudio\models` | `~/Library/Application Support/SovereignAIStudio/models` | `~/.local/share/sovereign-ai-studio/models` |
| Logs | `%LOCALAPPDATA%\SovereignAIStudio\logs` | `~/Library/Logs/SovereignAIStudio` | `~/.local/share/sovereign-ai-studio/logs` |
| Secrets | Windows Credential Manager | Keychain | libsecret |

### 2.3 GPU and Acceleration

| Platform | CUDA | MPS (Apple Silicon) | Vulkan/ROCm | CPU Fallback |
|---|---|---|---|---|
| Windows | Yes | No | Future | Yes |
| macOS | No | Yes (M1/M2/M3) | No | Yes |
| Linux | Yes | No | Future | Yes |

GPU availability is detected at runtime. The platform always falls back to CPU if no
accelerator is available. The UI shows detected hardware tier.

### 2.4 Credential Storage

| Platform | Primary | Fallback |
|---|---|---|
| Windows | Windows Credential Manager (DPAPI) | AES-256 encrypted file |
| macOS | Keychain | AES-256 encrypted file |
| Linux | libsecret / Secret Service | AES-256 encrypted file |

The encrypted fallback is used only when the OS credential manager is unavailable.
The fallback encryption key is derived from a machine-specific identifier.

### 2.5 File Locking

- SQLite WAL mode handles concurrent read/write safely
- Model files use advisory locks during loading to prevent concurrent load/delete
- Checkpoint files locked during save to prevent partial reads

### 2.6 Terminal Behavior

| Aspect | Windows | macOS | Linux |
|---|---|---|---|
| Default shell | `cmd.exe` or PowerShell | `/bin/zsh` or `/bin/bash` | `/bin/bash` or user-configured |
| Command execution | `cmd /c` or `powershell -c` | Configured shell | Configured shell |
| Line endings | CRLF → normalized to LF in processing | LF | LF |
| Unicode | UTF-8 via `PYTHONUTF8=1` (known ForgeMind issue) | UTF-8 default | UTF-8 default |

**Note:** The Windows `charmap` emoji encoding issue documented in the ForgeMind audit
(R-02) must be resolved before Sovereign on Windows. Setting `PYTHONUTF8=1` or
`PYTHONIOENCODING=utf-8` in the backend environment should fix this.

---

## 3. Platform Adapter Pattern

```mermaid
graph LR
    BC["Backend Core\n(platform-neutral)"]
    PA["Platform Adapter\nInterface"]
    WIN["Windows Adapter"]
    MAC["macOS Adapter"]
    LIN["Linux Adapter"]

    BC --> PA
    PA --> WIN
    PA --> MAC
    PA --> LIN
```

Platform adapters are responsible for:
- Credential store access
- Default path resolution
- GPU detection and runtime selection
- Process spawning differences
- Shell detection and configuration
- Installer/update mechanisms

---

## 4. Packaging Architecture

Packaging is implemented in Phase 18. This section defines the planned architecture.

### 4.1 Distribution Types

| Type | Contents | Platform |
|---|---|---|
| Windows installer (NSIS or WiX) | Desktop app + Python runtime + bundled dependencies | Windows |
| macOS .app bundle | Desktop app + Python runtime + bundled dependencies | macOS |
| Linux AppImage or .deb/.rpm | Desktop app + Python runtime + bundled dependencies | Linux |
| Portable offline bundle | Full install including local model (user-selected) | All |
| Developer source setup | Source + install scripts (no model bundled) | All |

### 4.2 What Is Bundled

| Component | Bundled in Core Installer | Reason |
|---|---|---|
| Electron desktop shell | Yes | Core product |
| React renderer build | Yes | Core product |
| Python runtime | Yes | Required backend |
| Core Python dependencies | Yes | Required |
| PyTorch (CPU build) | Yes (CPU) | Required for Model Lab |
| PyTorch (CUDA build) | Optional download | Large size; GPU-specific |
| NanoText-Core / ForgeMind modules | Yes | Core Model Lab |
| Local model files (GGUF, SafeTensors) | No (user downloads or adds) | Large size; user choice |
| SQLite | Yes (bundled with Python) | Required |

**Rule:** Large model files are not bundled in the core installer. Users download models
separately via the Model management interface or provide their own.

### 4.3 Code Signing

| Platform | Signing Requirement | Implementation Phase |
|---|---|---|
| Windows | Authenticode signing | Phase 18 |
| macOS | Apple notarization + Gatekeeper | Phase 18 |
| Linux | GPG signing for package repositories | Phase 18 |

### 4.4 Auto-Update

Auto-update is implemented in Phase 18 using platform-appropriate mechanisms:
- Windows: Squirrel or similar
- macOS: Sparkle or Electron auto-updater
- Linux: AppImage update or package repository

Auto-update verification:
- Update packages are signature-verified before installation
- User notified of available updates
- User controls when updates are applied
- Rollback to previous version supported

---

## 5. Offline and Portable Mode

**Offline bundle** includes:
- Full platform installation
- Selected local model(s)
- Local embedding model
- No cloud dependency

**Portable mode** (future):
- Self-contained directory — no installation required
- Run from USB drive or portable storage
- Platform-specific limitations documented

---

## 6. Cross-Platform CI Requirements (Planned — Phase 17)

- All three platforms must have separate build pipelines
- Each platform build must pass the full test suite
- Platform-specific tests must verify credential store, path handling, GPU detection
- Cross-platform compatibility tests must run in CI for all P0 requirements
- Visual regression baselines must be established per platform
