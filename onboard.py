"""
Onboarding Environment Validation Script

This script performs the following checks:
1. Python version (must be 3.10+)
2. Virtual environment verification
3. Installed packages listing
4. Checks for pylint and black
5. Internet connectivity test
6. Generates PASS/FAIL summary report
7. Saves report to setup_report.txt
"""

import sys
import subprocess
import importlib
from typing import Dict

REQUIRED_PYTHON_MAJOR = 3
REQUIRED_PYTHON_MINOR = 10
REPORT_FILE = "setup_report.txt"


def check_python_version() -> str:
    """Check if Python version is 3.10 or higher."""
    major = sys.version_info.major
    minor = sys.version_info.minor

    if (major, minor) >= (REQUIRED_PYTHON_MAJOR, REQUIRED_PYTHON_MINOR):
        return "PASS"
    print("WARNING: Python version is below 3.10")
    return "FAIL"


def check_virtual_environment() -> str:
    """Check if script is running inside a virtual environment."""
    if hasattr(sys, "base_prefix"):
        if sys.prefix != sys.base_prefix:
            return "PASS"
    print("ERROR: Not running inside a virtual environment")
    return "FAIL"


def list_installed_packages() -> str:
    """List all installed packages and their versions."""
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


def check_module_installed(module_name: str) -> str:
    """Check if a module can be imported."""
    try:
        importlib.import_module(module_name)
        return "PASS"
    except ImportError:
        return "FAIL"


def check_internet_connectivity() -> str:
    """Check internet connectivity using requests."""
    try:
        requests = importlib.import_module("requests")
        response = requests.get("https://www.google.com", timeout=5)
        if response.status_code == 200:
            return "PASS"
        return "FAIL"
    except Exception:  # pylint: disable=broad-except
        return "FAIL"


def generate_report(results: Dict[str, str]) -> str:
    """Generate formatted summary report."""
    lines = ["===== ONBOARDING ENVIRONMENT REPORT =====\n"]

    for check, result in results.items():
        lines.append(f"{check}: {result}")

    return "\n".join(lines)


def save_report(report_content: str) -> None:
    """Save report to setup_report.txt."""
    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        file.write(report_content)


def main() -> None:
    """Main execution function."""
    results = {
        "Python Version Check": check_python_version(),
        "Virtual Environment Check": check_virtual_environment(),
        "Pylint Installed": check_module_installed("pylint"),
        "Black Installed": check_module_installed("black"),
        "Internet Connectivity": check_internet_connectivity(),
    }

    installed_packages = list_installed_packages()
    report = generate_report(results)

    full_report = report + "\n\n===== INSTALLED PACKAGES =====\n" + installed_packages

    print(full_report)
    save_report(full_report)


if __name__ == "__main__":
    main()
