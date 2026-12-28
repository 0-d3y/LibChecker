#!/usr/bin/env python3
"""
LibChecker v2.0.0 — Python Package Auditor & Environment Manager by S4Tech (@0-d3y).
Checks installed Python libraries via `importlib.metadata` (no unsafe imports),
supports selective installation, pip cache cleanup, JSON reporting, and optional
Termux package maintenance without `shell=True`.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import shutil
import subprocess
import sys
from typing import Iterable

DEFAULT_LIBRARIES: tuple[str, ...] = (
    "requests",
    "httpx",
    "aiohttp",
    "beautifulsoup4",
    "lxml",
    "fastapi",
    "flask",
    "django",
    "pydantic",
    "sqlalchemy",
    "numpy",
    "pandas",
    "matplotlib",
    "scipy",
    "scikit-learn",
    "pillow",
    "pyyaml",
    "cryptography",
    "paramiko",
    "scapy",
    "pytest",
    "pytest-cov",
    "coverage",
    "rich",
    "click",
    "python-dotenv",
    "websockets",
    "redis",
    "pymongo",
    "gitpython",
    "jsonschema",
    "schedule",
)


def render_banner() -> str:
    try:
        import pyfiglet

        art = pyfiglet.figlet_format("LibChecker", font="slant")
        return f"{art}S4Tech (@0-d3y) | Telegram: @ye_7q | Instagram: @ye.rip\n"
    except ImportError:
        return (
            "=== LibChecker v2.0.0 ===\n"
            "S4Tech (@0-d3y) | Telegram: @ye_7q | Instagram: @ye.rip\n"
        )


def is_package_installed(package_name: str) -> tuple[bool, str | None]:
    """Check package installation safely via importlib.metadata."""
    try:
        version = importlib.metadata.version(package_name)
        return True, version
    except importlib.metadata.PackageNotFoundError:
        return False, None


def audit_packages(packages: Iterable[str]) -> list[dict[str, str | bool | None]]:
    """Return structured status for each requested package."""
    seen: set[str] = set()
    report: list[dict[str, str | bool | None]] = []
    for pkg in packages:
        normalized = pkg.strip()
        if not normalized or normalized.lower() in seen:
            continue
        seen.add(normalized.lower())
        installed, version = is_package_installed(normalized)
        report.append({"package": normalized, "installed": installed, "version": version})
    return report


def run_safe(argv: list[str], check: bool = False) -> int:
    """Execute a command safely without shell=True."""
    try:
        completed = subprocess.run(argv, check=check)
        return completed.returncode
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        print(f"[-] Command failed ({' '.join(argv)}): {exc}", file=sys.stderr)
        return 1


def update_termux_packages() -> int:
    """Run Termux pkg updates only when running inside a Termux environment."""
    if not shutil.which("pkg"):
        print("[!] Termux `pkg` command not detected; skipping system package update.")
        return 0
    for cmd in (["pkg", "update", "-y"], ["pkg", "upgrade", "-y"]):
        rc = run_safe(cmd, check=False)
        if rc != 0:
            return rc
    return 0


def clean_pip_cache() -> int:
    """Purge pip wheel/http cache safely."""
    print("[*] Cleaning pip cache...")
    return run_safe([sys.executable, "-m", "pip", "cache", "purge"], check=False)


def install_packages(packages: Iterable[str]) -> int:
    """Install missing packages with the active Python interpreter."""
    rc = 0
    for pkg in packages:
        print(f"[*] Installing {pkg}...")
        step_rc = run_safe([sys.executable, "-m", "pip", "install", pkg], check=False)
        if step_rc != 0:
            rc = step_rc
    return rc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="libchecker",
        description="Audit, install, and maintain Python libraries cleanly on Linux and Termux.",
    )
    parser.add_argument(
        "-p",
        "--packages",
        nargs="+",
        help="Specific packages to audit or install (defaults to curated Python toolkit).",
    )
    parser.add_argument(
        "--install",
        action="store_true",
        help="Automatically install packages reported as missing.",
    )
    parser.add_argument(
        "--clean-cache",
        action="store_true",
        help="Purge pip cache after checking.",
    )
    parser.add_argument(
        "--update-termux",
        action="store_true",
        help="Run `pkg update` and `pkg upgrade` when running on Termux.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output audit report as JSON.",
    )
    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Suppress ASCII banner output.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.no_banner and not args.json:
        print(render_banner())

    if args.update_termux:
        update_termux_packages()

    target_packages = args.packages if args.packages else DEFAULT_LIBRARIES
    report = audit_packages(target_packages)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        installed_count = sum(1 for item in report if item["installed"])
        for item in report:
            if item["installed"]:
                print(f"[+] {item['package']} == {item['version']}")
            else:
                print(f"[-] {item['package']} (missing)")
        print(f"\nSummary: {installed_count}/{len(report)} packages installed.")

    if args.install:
        missing = [str(item["package"]) for item in report if not item["installed"]]
        if missing:
            install_packages(missing)

    if args.clean_cache:
        clean_pip_cache()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
