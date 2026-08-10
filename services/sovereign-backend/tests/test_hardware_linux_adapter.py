"""Linux hardware adapter tests — Step 31. Uses fixture data, not real /proc."""
import pytest
from unittest.mock import patch, mock_open


# ── Fixtures ─────────────────────────────────────────────────────────────────

CPUINFO_FIXTURE = """\
processor\t: 0
vendor_id\t: GenuineIntel
model name\t: Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz
flags\t\t: fpu vme de pse tsc avx avx2 sse4_2 cx8
physical id\t: 0
cpu cores\t: 8

processor\t: 1
vendor_id\t: GenuineIntel
model name\t: Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz
flags\t\t: fpu vme de pse tsc avx avx2 sse4_2 cx8
physical id\t: 0
cpu cores\t: 8
"""

MEMINFO_FIXTURE = """\
MemTotal:       16384000 kB
MemFree:         2048000 kB
MemAvailable:    8192000 kB
Buffers:          512000 kB
Cached:          4096000 kB
"""

CPUINFO_NO_FLAGS = """\
processor\t: 0
vendor_id\t: AuthenticAMD
model name\t: AMD EPYC 7601
physical id\t: 0
"""


def test_cpu_linux_fixture():
    from sovereign_backend.hardware.platforms.linux import detect_cpu_linux
    with patch("builtins.open", mock_open(read_data=CPUINFO_FIXTURE)):
        cpu = detect_cpu_linux()
    assert cpu.vendor == "Intel"
    assert "avx2" in cpu.instruction_set_hints
    assert "sse4_2" in cpu.instruction_set_hints
    assert cpu.confidence == "reported"
    assert cpu.model_name is not None
    assert "serial" not in (cpu.model_name or "").lower()


def test_cpu_linux_no_flags():
    from sovereign_backend.hardware.platforms.linux import detect_cpu_linux
    with patch("builtins.open", mock_open(read_data=CPUINFO_NO_FLAGS)):
        cpu = detect_cpu_linux()
    assert cpu.vendor == "AMD"
    assert cpu.instruction_set_hints == []


def test_memory_linux_fixture():
    from sovereign_backend.hardware.platforms.linux import detect_memory_linux
    with patch("builtins.open", mock_open(read_data=MEMINFO_FIXTURE)):
        mem = detect_memory_linux()
    assert mem.total_bytes == 16384000 * 1024
    assert mem.available_bytes == 8192000 * 1024
    assert mem.available_bytes <= mem.total_bytes
    assert mem.availability_confidence == "verified"


def test_memory_linux_available_never_exceeds_total():
    """available_bytes <= total_bytes always."""
    bad_meminfo = "MemTotal: 1000 kB\nMemAvailable: 9999 kB\n"
    from sovereign_backend.hardware.platforms.linux import detect_memory_linux
    with patch("builtins.open", mock_open(read_data=bad_meminfo)):
        mem = detect_memory_linux()
    if mem.available_bytes and mem.total_bytes:
        assert mem.available_bytes <= mem.total_bytes


def test_cpu_linux_no_hostname_in_model_name():
    content = CPUINFO_FIXTURE + "hostname\t: my-secret-machine\n"
    from sovereign_backend.hardware.platforms.linux import detect_cpu_linux
    with patch("builtins.open", mock_open(read_data=content)):
        cpu = detect_cpu_linux()
    # model_name must not contain actual hostname value
    assert "my-secret-machine" not in (cpu.model_name or "")


def test_cpu_linux_proc_unreadable():
    """When /proc/cpuinfo is unreadable, falls back to common detection."""
    from sovereign_backend.hardware.platforms.linux import detect_cpu_linux
    with patch("builtins.open", side_effect=PermissionError("denied")):
        cpu = detect_cpu_linux()
    assert cpu.architecture != ""
