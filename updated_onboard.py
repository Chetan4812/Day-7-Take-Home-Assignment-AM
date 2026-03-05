"""
Advanced Onboarding Environment Validation Script

Features:
- Python version check (>=3.10)
- Virtual environment check
- Disk space check (<1GB warning)
- Installed packages listing
- pylint & black verification (with optional auto-fix)
- Internet connectivity test
- Timing for each check
- Summary report with PASS/FAIL
- Saves report to setup_report.txt
- Supports --verbose and --fix flags
"""

import sys
import subprocess
import importlib
import argparse
import shutil
import time
from typing import Dict, Tuple

REQUIRED_PYTHON = (3, 10)
REPORT_FILE = "setup_report.txt"
MIN_DISK_GB = 1


def timed_check(function):
    """Decorator to measure execution time of checks."""

    def wrapper(*args, **kwargs) -> Tuple[str, float]:
        start_time = time.time()
        result = function(*args, **kwargs)
        elapsed = time.time() - start_time
        return result, elapsed

    return wrapper


@timed_check
def check_python_version() -> str:
    """Check Python version."""
    if sys.version_info >= REQUIRED_PYTHON:
        return "PASS"
    print("WARNING: Python version is below 3.10")
    return "FAIL"


@timed_check
def check_virtual_environment() -> str:
    """Check if running inside virtual environment."""
    if hasattr(sys, "base_prefix") and sys.prefix != sys.base_prefix:
        return "PASS"
    print("ERROR: Not running inside a virtual environment")
    return "FAIL"


@timed_check
def check_disk_space() -> str:
    """Check available disk space."""
    total, used, free = shutil.disk_usage("/")
    free_gb = free / (1024**3)

    if free_gb < MIN_DISK_GB:
        print(f"WARNING: Low disk space ({free_gb:.2f} GB available)")
        return "FAIL"
    return "PASS"


@timed_check
def check_module_installed(module_name: str, fix: bool = False) -> str:
    """Check if module is installed. Optionally auto-fix."""
    try:
        importlib.import_module(module_name)
        return "PASS"
    except ImportError:
        if fix:
            print(f"Attempting to install {module_name}...")
            subprocess.run(
                [sys.executable, "-m", "pip", "install", module_name],
                check=False,
            )
            try:
                importlib.import_module(module_name)
                return "PASS"
            except ImportError:
                return "FAIL"
        return "FAIL"


@timed_check
def check_internet_connectivity() -> str:
    """Test internet connectivity using requests."""
    try:
        requests = importlib.import_module("requests")
        response = requests.get("https://www.google.com", timeout=5)
        return "PASS" if response.status_code == 200 else "FAIL"
    except Exception:  # pylint: disable=broad-except
        return "FAIL"


def list_installed_packages(verbose: bool) -> str:
    """List installed packages."""
    if not verbose:
        return ""

    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "list"],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout
    except subprocess.CalledProcessError:
        return "Unable to retrieve installed packages."


def generate_report(results: Dict[str, Tuple[str, float]], total_time: float) -> str:
    """Generate formatted report."""
    lines = ["===== ONBOARDING ENVIRONMENT REPORT =====\n"]

    for check, (status, duration) in results.items():
        lines.append(f"{check}: {status} (Time: {duration:.4f} sec)")

    lines.append(f"\nTotal Execution Time: {total_time:.4f} sec")
    return "\n".join(lines)


def save_report(content: str) -> None:
    """Save report to file."""
    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        file.write(content)


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Onboarding Environment Validation Tool"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show detailed output including installed packages",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Attempt to auto-install missing required packages",
    )
    return parser.parse_args()


def main():
    """Main execution."""
    args = parse_arguments()

    overall_start = time.time()

    results = {}

    results["Python Version Check"] = check_python_version()
    results["Virtual Environment Check"] = check_virtual_environment()
    results["Disk Space Check"] = check_disk_space()
    results["Pylint Installed"] = check_module_installed("pylint", args.fix)
    results["Black Installed"] = check_module_installed("black", args.fix)
    results["Internet Connectivity"] = check_internet_connectivity()

    total_time = time.time() - overall_start

    report = generate_report(results, total_time)

    if args.verbose:
        packages = list_installed_packages(True)
        report += "\n\n===== INSTALLED PACKAGES =====\n" + packages

    print(report)
    save_report(report)


if __name__ == "__main__":
    main()