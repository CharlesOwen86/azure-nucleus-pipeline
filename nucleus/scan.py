"""Refuse committed secrets. Azure keys, PEMs, dotenv, tfvars."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from nucleus.settings import ROOT

SKIP_DIR_NAMES = {
    ".git",
    ".venv",
    "venv",
    ".pytest_cache",
    ".ruff_cache",
    ".terraform",
    "__pycache__",
    "dist",
    "data",
}

AZURE_ACCOUNT_KEY = re.compile(r"(?i)AccountKey=([A-Za-z0-9+/=]{16,})")
PEM_BLOCK = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")
ASSIGNED_SECRET = re.compile(
    r"(?i)(client_secret|clientsecret|storage_account_key|access_key|password|github_token)"
    r"\s*[=:]\s*['\"][^'\"]{8,}['\"]"
)
SAS_TOKEN = re.compile(r"(?i)[?&]sig=[A-Za-z0-9%]+")

SCAN_SUFFIXES = {
    ".py",
    ".tf",
    ".yml",
    ".yaml",
    ".json",
    ".md",
    ".toml",
    ".txt",
    ".example",
    ".env",
    ".sql",
    ".dax",
    ".ipynb",
}


@dataclass
class ScanFinding:
    path: str
    kind: str
    line: int


@dataclass
class ScanReport:
    findings: list[ScanFinding] = field(default_factory=list)
    files_scanned: int = 0

    @property
    def ok(self) -> bool:
        return not self.findings


def _iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIR_NAMES for part in path.parts):
            continue
        if path.name in {".env", "terraform.tfvars"}:
            files.append(path)
            continue
        if path.suffix.lower() in SCAN_SUFFIXES or path.name in {".gitignore", "Makefile"}:
            files.append(path)
    return files


def scan_tree(root: Path | None = None) -> ScanReport:
    base = root or ROOT
    report = ScanReport()
    for path in _iter_files(base):
        report.files_scanned += 1
        rel = str(path.relative_to(base)).replace("\\", "/")
        if path.name == ".env":
            report.findings.append(ScanFinding(rel, "dotenv_present", 0))
            continue
        if path.name == "terraform.tfvars":
            report.findings.append(ScanFinding(rel, "tfvars_present", 0))
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line_no, line in enumerate(text.splitlines(), start=1):
            if AZURE_ACCOUNT_KEY.search(line):
                report.findings.append(ScanFinding(rel, "azure_account_key", line_no))
            if PEM_BLOCK.search(line):
                report.findings.append(ScanFinding(rel, "private_key", line_no))
            if ASSIGNED_SECRET.search(line):
                report.findings.append(ScanFinding(rel, "assigned_secret", line_no))
            if SAS_TOKEN.search(line) and "example" not in line.lower():
                report.findings.append(ScanFinding(rel, "sas_token", line_no))
    return report


def format_report(report: ScanReport) -> str:
    if report.ok:
        return f"scan ok: {report.files_scanned} files, no secrets"
    lines = [f"scan failed: {len(report.findings)} finding(s) in {report.files_scanned} files"]
    for item in report.findings:
        lines.append(f"  {item.path}:{item.line} {item.kind}")
    return "\n".join(lines)
