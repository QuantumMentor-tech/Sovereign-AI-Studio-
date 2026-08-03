# Optional, Platform-Specific, and Hardware Dependencies

> **Status:** Defined — Phase 2 Step 11

---

## 1. Purpose

This document defines how optional, platform-specific, and hardware-accelerator dependencies
are handled in Sovereign AI Studio to keep the core installation small and maintainable while
supporting diverse hardware configurations.

---

## 2. Mandatory Principles

- **Core installation must remain as small as practical.** Users without GPUs must be able to install and run the core application.
- **Optional accelerators must not break CPU-only installation.** Removing optional groups must not cause import errors or startup failures.
- **Optional package import failures must be handled clearly.** Missing optional libraries return a clear unsupported-state error, not a raw import exception.
- **Platform-specific dependencies must use explicit markers.** Never rely on silent skip behavior.
- **Unsupported combinations must fail with actionable guidance.** The user must know what to install or what hardware is required.
- **Platform-specific packages must not leak into unrelated platforms.** Windows-only packages must not install on macOS or Linux.

---

## 3. CPU-Only Baseline

The core Sovereign AI Studio installation must operate on CPU-only hardware for:
- Application launch and basic operation
- Agent orchestration with remote or API-based models
- SQLite-backed memory and knowledge
- ForgeMind Model Lab CLI (unchanged from ForgeMind baseline)

CPU-only baseline does not include:
- Local model inference (requires at minimum a CPU inference runtime)
- Embedding generation (requires an embedding model runtime)
- GPU-accelerated training

---

## 4. Windows Dependencies

| Type | Examples | When Required |
|---|---|---|
| Windows native packages | `pywin32` (if needed) | System integration features |
| Build tools (dev only) | Windows Build Tools, MSVC | Building native Node extensions in dev |
| Signing tools | `signtool.exe` (Windows SDK) | Release packaging only |

Windows-specific packages must use `sys_platform == 'win32'` markers.

---

## 5. macOS Dependencies

| Type | Examples | When Required |
|---|---|---|
| Apple Silicon inference | `torch` with MPS support | Local model inference on Apple Silicon |
| macOS system integration | `pyobjc` (if needed) | macOS-specific application features |
| Signing tools | `codesign`, `notarytool` (Xcode CLI tools) | Release packaging only |

macOS-specific packages must use `sys_platform == 'darwin'` markers.
Apple Silicon packages must also use `platform_machine == 'arm64'`.

---

## 6. Linux Dependencies

| Type | Examples | When Required |
|---|---|---|
| Linux system integration | D-Bus bindings (if needed) | Desktop integration features |
| AppImage/Snap tools | Packaging tools | Release packaging only |
| Secret Service integration | `secretstorage` (Linux credential store) | Credential management |

Linux-specific packages must use `sys_platform == 'linux'` markers.

---

## 7. CUDA Dependencies

CUDA packages support NVIDIA GPU acceleration.

| Package Type | Policy |
|---|---|
| CUDA-specific PyTorch | Optional group `cuda`; not in default install |
| CUDA runtime libraries | System-level; not declared as Python packages |
| CUDA version requirements | Documented alongside GPU setup guide |

Rules:
- CUDA packages must not be installed on systems without CUDA-capable hardware.
- CUDA package installation must not fail the application startup when CUDA is absent.
- Multiple CUDA versions may require separate PyTorch wheel variants — document the matrix.
- CUDA is never required for local-only mode operation with API-based models.

---

## 8. Apple Silicon and MPS

Apple Silicon (arm64) supports Metal Performance Shaders (MPS) for GPU acceleration.

| Package Type | Policy |
|---|---|
| MPS-enabled PyTorch | Standard torch on macOS arm64 supports MPS |
| Metal-specific libraries | Optional group `apple-silicon` |

Rules:
- MPS usage must be opt-in at the runtime level (detected, not assumed).
- MPS must not cause failures on Intel macOS.
- The optional group must be installable independently of CUDA groups.

---

## 9. Native Build Tools

Native extensions (Rust-based tokenizers, llama.cpp bindings, etc.) may require build tools.

| Platform | Required Tools | Phase |
|---|---|---|
| Windows | Visual C++ Build Tools or MSVC | Phase 18 |
| macOS | Xcode Command Line Tools | Phase 18 |
| Linux | GCC or Clang, cmake, python3-dev | Phase 18 |

Build tools are developer and CI requirements, not end-user installation requirements.
Prebuilt binary wheels should be available for supported platforms to avoid requiring build tools for users.

---

## 10. Optional Media, OCR, and Browser Automation

These categories are future optional features — not defined in Step 11.

| Category | Future Group | Notes |
|---|---|---|
| Media processing | `media` | Video, audio, image conversion |
| OCR | `ocr` | Document scanning and text extraction |
| Browser automation | Review required | High-risk category — additional security review |

Browser automation packages are in the **high-risk dependency category** and require additional security review (see security policy).

---

## 11. Packaging Dependencies

Release packaging requires platform-specific tools that are not ordinary runtime dependencies.

| Platform | Tools | Phase |
|---|---|---|
| All | Electron Forge or Electron Builder | Phase 18 |
| Windows | NSIS or WiX toolset for installer | Phase 18 |
| macOS | `dmgbuild` or equivalent | Phase 18 |
| Linux | AppImage tools or rpm/deb builders | Phase 18 |

Packaging tools are `devDependencies` or optional build-only groups. They must not be in the production runtime.

---

## 12. Runtime Detection

When optional hardware acceleration is available, the runtime must:
1. Attempt to detect the capability.
2. Log the detected hardware state at startup.
3. Fall back to CPU gracefully when the capability is absent.
4. Never fail startup due to missing optional hardware.
5. Expose the hardware capability state to the user interface.

---

## 13. Installation Failure Behavior

When an optional group is installed on an unsupported system:
- Provide a clear error message identifying the unsupported combination.
- Identify what hardware, OS version, or driver is required.
- Provide guidance for how to proceed (install the correct variant or use CPU-only mode).
- Never silently install the wrong variant (e.g., a CUDA build on a machine with no NVIDIA GPU).

---

## 14. Testing Matrix

Optional and platform-specific dependencies must be tested on:

| Configuration | Target Level |
|---|---|
| CPU-only on Windows | Required |
| CPU-only on macOS (Intel) | Required |
| CPU-only on macOS (Apple Silicon) | Required |
| CPU-only on Linux | Required |
| NVIDIA GPU on Windows | Optional — CI when hardware available |
| NVIDIA GPU on Linux | Optional — CI when hardware available |
| Apple Silicon MPS | Optional — CI when hardware available |

---

## 15. Offline Bundle Impact

Optional packages — especially GPU runtimes and large embedding models — significantly increase
the size of offline installation bundles. Platform-specific optional groups must have
separate offline bundles when applicable.

Model files are not included in offline package bundles. They are downloaded separately with
user approval when `auto_download_models` is enabled.
