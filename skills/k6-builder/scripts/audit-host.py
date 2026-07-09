#!/usr/bin/env python3

import json
import os
import platform
import subprocess
from typing import List, Optional


def safe_exec(command: List[str]) -> Optional[str]:
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except Exception:
        return None


def get_fd_limit() -> Optional[int]:
    if os.name == "nt":
        return None

    output = safe_exec(["sh", "-lc", "ulimit -n"])
    if not output:
        return None

    try:
        return int(output)
    except ValueError:
        return None


def parse_int(value: Optional[str]) -> Optional[int]:
    if value is None:
        return None

    try:
        return int(value)
    except ValueError:
        return None


def get_port_budget(first: int, last: int) -> Optional[int]:
    if last <= first:
        return None

    return last - first + 1


def get_linux_ephemeral_port_budget() -> Optional[int]:
    try:
        with open("/proc/sys/net/ipv4/ip_local_port_range", "r", encoding="utf-8") as file_obj:
            values = file_obj.read().strip().split()
    except Exception:
        return None

    if len(values) != 2:
        return None

    first = parse_int(values[0])
    last = parse_int(values[1])
    if first is None or last is None:
        return None

    return get_port_budget(first, last)


def get_darwin_ephemeral_port_budget() -> Optional[int]:
    first = parse_int(safe_exec(["sysctl", "-n", "net.inet.ip.portrange.first"]))
    last = parse_int(safe_exec(["sysctl", "-n", "net.inet.ip.portrange.last"]))

    if first is None or last is None:
        return None

    return get_port_budget(first, last)


def get_ephemeral_port_budget() -> Optional[int]:
    system = platform.system().lower()

    if system == "linux":
        return get_linux_ephemeral_port_budget()

    if system == "darwin":
        return get_darwin_ephemeral_port_budget()

    return None


def bytes_to_gib(value: int) -> float:
    return round(value / (1024**3), 2)


def get_darwin_free_memory_bytes() -> Optional[int]:
    page_size = parse_int(safe_exec(["sysctl", "-n", "hw.pagesize"]))
    free_pages = parse_int(safe_exec(["sysctl", "-n", "vm.page_free_count"]))
    speculative_pages = parse_int(safe_exec(["sysctl", "-n", "vm.page_speculative_count"]))

    if page_size is None or free_pages is None:
        return None

    speculative = speculative_pages if speculative_pages is not None else 0
    if page_size <= 0 or free_pages < 0 or speculative < 0:
        return None

    return page_size * (free_pages + speculative)


def get_sysconf_free_memory_bytes() -> Optional[int]:
    if not hasattr(os, "sysconf"):
        return None

    if "SC_PAGE_SIZE" not in os.sysconf_names or "SC_AVPHYS_PAGES" not in os.sysconf_names:
        return None

    page_size = os.sysconf("SC_PAGE_SIZE")
    available_pages = os.sysconf("SC_AVPHYS_PAGES")
    if isinstance(page_size, int) and isinstance(available_pages, int) and page_size > 0 and available_pages > 0:
        return page_size * available_pages

    return None


def get_free_memory_bytes() -> int:
    system = platform.system().lower()

    if system == "darwin":
        darwin_free_memory = get_darwin_free_memory_bytes()
        if darwin_free_memory is not None:
            return darwin_free_memory

    sysconf_free_memory = get_sysconf_free_memory_bytes()
    if sysconf_free_memory is not None:
        return sysconf_free_memory

    return 0


free_mem_bytes = get_free_memory_bytes()

machine_profile = {
    "logical_cpu": os.cpu_count() or 0,
    "free_ram_gb": bytes_to_gib(free_mem_bytes),
    "free_mem_mb": round(free_mem_bytes / (1024 * 1024)),
    "fd_limit": get_fd_limit(),
    "ephemeral_port_budget": get_ephemeral_port_budget(),
    "platform": platform.system().lower(),
}

print(json.dumps(machine_profile))