from __future__ import annotations

import argparse
import json
import os
import platform
import shlex
import shutil
import subprocess
import sys
import hashlib
import getpass
from collections import OrderedDict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Sequence

try:
    from rich.align import Align
    from rich.box import DOUBLE, ROUNDED
    from rich.console import Console
    from rich.columns import Columns
    from rich.panel import Panel
    from rich.prompt import Confirm, Prompt
    from rich.syntax import Syntax
    from rich.table import Table
    from rich.text import Text

    HAS_RICH = True
except ImportError:
    HAS_RICH = False


@dataclass(frozen=True)
class PackageGroup:
    title: str
    packages: Sequence[str]
    description: str


KALI_QUICK_PACKS = OrderedDict(
    [
        (
            "Kali Default",
            PackageGroup(
                title="Kali Default",
                packages=("kali-linux-default",),
                description="Default desktop install for general use.",
            ),
        ),
        (
            "Kali Large",
            PackageGroup(
                title="Kali Large",
                packages=("kali-linux-large",),
                description="Older larger tool selection with broader coverage.",
            ),
        ),
        (
            "Kali Everything",
            PackageGroup(
                title="Kali Everything",
                packages=("kali-linux-everything",),
                description="Every Kali metapackage and tool set available.",
            ),
        ),
        (
            "Kali Top 10",
            PackageGroup(
                title="Kali Top 10",
                packages=("kali-tools-top10",),
                description="Frequently used tools for fast setup.",
            ),
        ),
    ]
)


KALI_CATEGORY_PACKS = OrderedDict(
    [
        (
            "Information Gathering",
            PackageGroup(
                title="Information Gathering",
                packages=("kali-tools-information-gathering",),
                description="Open-source intelligence and recon tooling.",
            ),
        ),
        (
            "Vulnerability Assessment",
            PackageGroup(
                title="Vulnerability Assessment",
                packages=("kali-tools-vulnerability",),
                description="Scanning and assessment utilities.",
            ),
        ),
        (
            "Web Applications",
            PackageGroup(
                title="Web Applications",
                packages=("kali-tools-web",),
                description="Web app testing and exploitation tools.",
            ),
        ),
        (
            "Database Attacks",
            PackageGroup(
                title="Database Attacks",
                packages=("kali-tools-database",),
                description="Database enumeration and attack helpers.",
            ),
        ),
        (
            "Password Attacks",
            PackageGroup(
                title="Password Attacks",
                packages=("kali-tools-passwords",),
                description="Online and offline credential attacks.",
            ),
        ),
        (
            "Wireless",
            PackageGroup(
                title="Wireless",
                packages=("kali-tools-wireless",),
                description="Wi-Fi, Bluetooth, RFID and SDR related tooling.",
            ),
        ),
        (
            "Reverse Engineering",
            PackageGroup(
                title="Reverse Engineering",
                packages=("kali-tools-reverse-engineering",),
                description="Binary analysis and malware reverse engineering.",
            ),
        ),
        (
            "Exploitation",
            PackageGroup(
                title="Exploitation",
                packages=("kali-tools-exploitation",),
                description="Commonly used exploitation frameworks and helpers.",
            ),
        ),
        (
            "Social Engineering",
            PackageGroup(
                title="Social Engineering",
                packages=("kali-tools-social-engineering",),
                description="Phishing and human-targeted testing tools.",
            ),
        ),
        (
            "Sniffing and Spoofing",
            PackageGroup(
                title="Sniffing and Spoofing",
                packages=("kali-tools-sniffing-spoofing",),
                description="Traffic capture, MITM and spoofing tools.",
            ),
        ),
        (
            "Post Exploitation",
            PackageGroup(
                title="Post Exploitation",
                packages=("kali-tools-post-exploitation",),
                description="Persistence, pivoting and follow-on access tooling.",
            ),
        ),
        (
            "Forensics",
            PackageGroup(
                title="Forensics",
                packages=("kali-tools-forensics",),
                description="Live and offline investigation tools.",
            ),
        ),
        (
            "Reporting",
            PackageGroup(
                title="Reporting",
                packages=("kali-tools-reporting",),
                description="Reporting and documentation helpers.",
            ),
        ),
        (
            "Hardware",
            PackageGroup(
                title="Hardware",
                packages=("kali-tools-hardware",),
                description="Hardware hacking and embedded tooling.",
            ),
        ),
        (
            "Crypto and Stego",
            PackageGroup(
                title="Crypto and Stego",
                packages=("kali-tools-crypto-stego",),
                description="Cryptography and steganography utilities.",
            ),
        ),
        (
            "Fuzzing",
            PackageGroup(
                title="Fuzzing",
                packages=("kali-tools-fuzzing",),
                description="Protocol and input fuzzing tools.",
            ),
        ),
        (
            "802.11",
            PackageGroup(
                title="802.11",
                packages=("kali-tools-802-11",),
                description="Wi-Fi specific tooling.",
            ),
        ),
        (
            "Bluetooth",
            PackageGroup(
                title="Bluetooth",
                packages=("kali-tools-bluetooth",),
                description="Bluetooth protocol tooling.",
            ),
        ),
        (
            "RFID",
            PackageGroup(
                title="RFID",
                packages=("kali-tools-rfid",),
                description="Radio-frequency identification tools.",
            ),
        ),
        (
            "SDR",
            PackageGroup(
                title="SDR",
                packages=("kali-tools-sdr",),
                description="Software-defined radio tools.",
            ),
        ),
        (
            "VoIP",
            PackageGroup(
                title="VoIP",
                packages=("kali-tools-voip",),
                description="Voice over IP testing tools.",
            ),
        ),
        (
            "Windows Resources",
            PackageGroup(
                title="Windows Resources",
                packages=("kali-tools-windows-resources",),
                description="Resources and tooling aimed at Windows targets.",
            ),
        ),
        (
            "Labs",
            PackageGroup(
                title="Labs",
                packages=("kali-linux-labs",),
                description="Practice environments and training labs.",
            ),
        ),
    ]
)


PARROT_FALLBACK_GROUPS = OrderedDict(
    [
        (
            "Parrot Full",
            PackageGroup(
                title="Parrot Full",
                packages=("parrot-tools-full",),
                description="Full Parrot tool bundle when available.",
            ),
        ),
        (
            "Parrot Top 10",
            PackageGroup(
                title="Parrot Top 10",
                packages=("parrot-tools-top10",),
                description="Commonly used Parrot tool collection.",
            ),
        ),
    ]
)

INDIVIDUAL_TOOLS = OrderedDict(
    [
        ("Nmap", PackageGroup(title="Nmap", packages=("nmap",), description="Network discovery and security auditing.")),
        ("Wireshark", PackageGroup(title="Wireshark", packages=("wireshark",), description="Network protocol analyzer.")),
        ("Metasploit", PackageGroup(title="Metasploit Framework", packages=("metasploit-framework",), description="Penetration testing framework.")),
        ("Burp Suite", PackageGroup(title="Burp Suite", packages=("burpsuite",), description="Web vulnerability scanner & proxy.")),
        ("SQLmap", PackageGroup(title="SQLmap", packages=("sqlmap",), description="Automatic SQL injection and database takeover.")),
        ("Aircrack-ng", PackageGroup(title="Aircrack-ng", packages=("aircrack-ng",), description="WiFi security auditing tools suite.")),
        ("John the Ripper", PackageGroup(title="John the Ripper", packages=("john",), description="Fast password cracker.")),
        ("Hashcat", PackageGroup(title="Hashcat", packages=("hashcat",), description="Advanced password recovery utility.")),
        ("Hydra", PackageGroup(title="Hydra", packages=("hydra",), description="Network logon cracker.")),
        ("Gobuster", PackageGroup(title="Gobuster", packages=("gobuster",), description="Directory/File, DNS and VHost busting tool.")),
        ("Dirb", PackageGroup(title="Dirb", packages=("dirb",), description="Web content scanner.")),
        ("ffuf", PackageGroup(title="ffuf", packages=("ffuf",), description="Fast web fuzzer written in Go.")),
        ("Nikto", PackageGroup(title="Nikto", packages=("nikto",), description="Web server scanner.")),
        ("WPScan", PackageGroup(title="WPScan", packages=("wpscan",), description="Black box WordPress vulnerability scanner.")),
        ("Responder", PackageGroup(title="Responder", packages=("responder",), description="LLMNR, NBT-NS and MDNS poisoner.")),
        ("Netcat", PackageGroup(title="Netcat", packages=("netcat-traditional",), description="TCP/IP swiss army knife.")),
        ("Proxychains", PackageGroup(title="Proxychains", packages=("proxychains4",), description="Proxifier for network tools.")),
        ("BloodHound", PackageGroup(title="BloodHound", packages=("bloodhound",), description="Active Directory domain admin enumerator.")),
        ("CrackMapExec", PackageGroup(title="CrackMapExec", packages=("crackmapexec",), description="Swiss army knife for pentesting networks.")),
    ]
)

class LenluToolsInstaller:
    def __init__(self, dry_run: bool = False, list_only: bool = False, non_interactive: bool = False):
        self.console = Console() if HAS_RICH else None
        self.dry_run = dry_run
        self.list_only = list_only
        self.non_interactive = non_interactive

        self.script_dir = Path(__file__).resolve().parent
        self.workspace_root = self.script_dir
        self.install_root = self.workspace_root / "workspace"
        self.logs_dir = self.script_dir / "logs"
        self.plans_dir = self.script_dir / "plans"
        self.manifests_dir = self.script_dir / "manifests"
        self.downloads_dir = self.script_dir / "downloads"
        self.lock_file = self.script_dir / ".lenlu.lock"
        self.locked_secret = os.environ.get("LENLU_EDIT_SECRET", "")

        self.log_file = None
        self.backend = self.detect_backend()
        self.target_distro = self.detect_target_distro()
        self._parrot_packages: list[str] | None = None
        self._repo_tools: list[str] | None = None

    def ensure_workspace(self) -> None:
        for directory in (self.logs_dir, self.plans_dir, self.manifests_dir, self.downloads_dir, self.install_root):
            directory.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = self.logs_dir / f"lenlu-tools-{stamp}.log"
        self.log_file.write_text("", encoding="utf-8")

    def get_parrot_packages(self) -> list[str]:
        if self._parrot_packages is None:
            self._parrot_packages = []
        return self._parrot_packages

    def load_parrot_packages(self) -> list[str]:
        if self._parrot_packages is None or not self._parrot_packages:
            self._parrot_packages = self.discover_parrot_packages()
        return self._parrot_packages

    def log(self, message: str) -> None:
        if not self.log_file:
            return

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.log_file.open("a", encoding="utf-8") as handle:
            handle.write(f"[{timestamp}] {message}\n")

    def ensure_edit_access(self) -> None:
        if self.locked_secret:
            return

        if not self.lock_file.exists():
            self.lock_file.write_text("locked", encoding="utf-8")

        if HAS_RICH:
            self.console.print(Panel.fit(
                "[bold yellow]Protected Edit Mode[/bold yellow]\n"
                "This tool is locked for edits unless the local secret is provided.",
                title="[bold red]Access Control[/bold red]",
                border_style="red",
                box=ROUNDED,
            ))

        entered = getpass.getpass("Enter LENLU edit password: ")
        expected_hash = hashlib.sha256("tool1@lenlu.git".encode("utf-8")).hexdigest()
        entered_hash = hashlib.sha256(entered.encode("utf-8")).hexdigest()
        if entered_hash != expected_hash:
            raise PermissionError("Invalid edit password.")

    def workspace_install_path(self) -> Path:
        return self.install_root

    def detect_backend(self) -> str:
        if platform.system() == "Windows":
            if HAS_RICH:
                self.console.clear()
                self.console.print(Panel.fit(
                    "[bold cyan]Select Target OS Environment[/bold cyan]\n"
                    "[white]1.[/white] 🐧 [bold green]Linux[/bold green] [dim](Uses WSL if available, or manual apt command)[/dim]\n"
                    "[white]2.[/white] 🪟 [bold blue]Windows[/bold blue] [dim](Uses winget to install Windows versions of tools)[/dim]",
                    title="[bold yellow]Environment Setup[/bold yellow]",
                    border_style="cyan",
                    box=ROUNDED
                ))
                try:
                    choice = Prompt.ask("Enter choice", choices=["1", "2"], default="1")
                    if choice == "2":
                        return "windows"
                except (KeyboardInterrupt, EOFError):
                    pass
            else:
                print("Select target OS for installation:")
                print("1. Linux (Uses WSL if available, or manual apt command)")
                print("2. Windows (Uses winget to install Windows versions of tools)")
                try:
                    choice = input("Enter choice [1 or 2, default 1]: ").strip()
                    if choice == "2":
                        return "windows"
                except (KeyboardInterrupt, EOFError):
                    pass
            
            if shutil.which("wsl.exe"):
                return "wsl"
            return "manual"
            
        if shutil.which("apt"):
            return "native"
        return "manual"

    def detect_target_distro(self) -> str:
        if self.backend != "wsl":
            return ""

        try:
            result = subprocess.run(
                ["wsl.exe", "-l", "-q"],
                capture_output=True,
                text=True,
                check=False,
                timeout=5,
            )
            for line in result.stdout.splitlines():
                line = line.strip()
                if line:
                    return line
        except Exception:
            return ""

        return ""

    def discover_parrot_packages(self) -> list[str]:
        discovered: list[str] = []

        self.manifests_dir.mkdir(parents=True, exist_ok=True)

        if self.backend in ("manual", "windows"):
            return [package for group in PARROT_FALLBACK_GROUPS.values() for package in group.packages]

        try:
            output = self.run_os_command("apt-cache search --names-only '^parrot-tools'", capture_output=True)
            for line in output.splitlines():
                entry = line.strip().split()[0] if line.strip() else ""
                if entry.startswith("parrot-tools"):
                    discovered.append(entry)
        except Exception:
            discovered = []

        discovered = sorted(set(discovered))
        if not discovered:
            discovered = [package for group in PARROT_FALLBACK_GROUPS.values() for package in group.packages]

        cache_path = self.manifests_dir / "parrot-packages.json"
        cache_payload = {
            "created_at": datetime.now().isoformat(),
            "backend": self.backend,
            "packages": discovered,
        }
        cache_path.write_text(json.dumps(cache_payload, indent=2), encoding="utf-8")

        return discovered

    def discover_repo_tools(self) -> list[str]:
        if self._repo_tools is not None:
            return self._repo_tools

        tools: list[str] = []
        for path in sorted(self.downloads_dir.iterdir()) if self.downloads_dir.exists() else []:
            if path.is_dir():
                tools.append(path.name)
        self._repo_tools = tools
        return tools

    def is_root(self) -> bool:
        return hasattr(os, "geteuid") and os.geteuid() == 0

    def linux_prefix(self) -> str:
        if self.backend in ("manual", "windows"):
            return ""
        if self.is_root() or not shutil.which("sudo"):
            return ""
        return "sudo "

    def run_os_command(self, command: str, capture_output: bool = False) -> str:
        if self.backend == "manual":
            raise RuntimeError("No suitable environment available for automated install.")

        if self.backend == "windows":
            if capture_output:
                result = subprocess.run(["powershell.exe", "-Command", command], capture_output=True, text=True, check=False)
                return (result.stdout or "") + (result.stderr or "")
            subprocess.run(["powershell.exe", "-Command", command], check=False)
            return ""

        if self.backend == "native":
            if capture_output:
                result = subprocess.run(command, shell=True, capture_output=True, text=True, check=False)
                return (result.stdout or "") + (result.stderr or "")
            subprocess.run(command, shell=True, check=False)
            return ""

        wsl_command = ["bash", "-lc", command]
        if self.target_distro:
            wsl_command = ["-d", self.target_distro, "--"] + wsl_command

        if capture_output:
            result = subprocess.run(["wsl.exe", *wsl_command], capture_output=True, text=True, check=False)
            return (result.stdout or "") + (result.stderr or "")

        subprocess.run(["wsl.exe", *wsl_command], check=False)
        return ""

    def banner(self) -> None:
        if not HAS_RICH:
            print("LENLU Tools Installer")
            return

        art = r"""[bold cyan]
  _      ______ _   _ _      _    _ 
 | |    |  ____| \ | | |    | |  | |
 | |    | |__  |  \| | |    | |  | |
 | |    |  __| | . ` | |    | |  | |
 | |____| |____| |\  | |____| |__| |
 |______|______|_| \_|______|\____/ 
                                    [/bold cyan]"""

        title = Text.from_markup(art)
        title.append("\nPentesting tool packs installer for windows/linux", style="bold white")

        panel = Panel.fit(
            title,
            border_style="bright_cyan",
            box=ROUNDED,
            padding=(1, 4),
            title="[bold yellow]Terminal Tools[/bold yellow]",
            subtitle="[italic white]by ARUNESH[/italic white]",
        )
        self.console.print(Align.center(panel))

    def system_summary_panel(self) -> Panel:
        if not HAS_RICH:
            return None  # type: ignore[return-value]

        table = Table.grid(expand=True)
        table.add_column(style="bold cyan", ratio=1)
        table.add_column(style="white", ratio=3)

        table.add_row("Workspace", str(self.script_dir))
        table.add_row("Backend", self.backend)
        table.add_row("Target Distro", self.target_distro or "auto / local")
        table.add_row("Log File", str(self.log_file) if self.log_file else "pending")

        return Panel(table, title="Environment", border_style="bright_blue", box=DOUBLE)

    def stats_panel(self) -> Panel:
        if not HAS_RICH:
            return None  # type: ignore[return-value]

        kali_total = len({package for group in list(KALI_QUICK_PACKS.values()) + list(KALI_CATEGORY_PACKS.values()) for package in group.packages})
        parrot_total = len(self.get_parrot_packages())
        total_all = len(self.all_known_packages())

        table = Table.grid(expand=True)
        table.add_column(style="bold green", ratio=1)
        table.add_column(style="white", ratio=1)

        table.add_row("Kali quick packs", str(len(KALI_QUICK_PACKS)))
        table.add_row("Kali categories", str(len(KALI_CATEGORY_PACKS)))
        table.add_row("Kali unique packages", str(kali_total))
        table.add_row("Parrot packs", str(parrot_total))
        table.add_row("Total unique packages", str(total_all))

        return Panel(table, title="Catalog", border_style="bright_magenta", box=DOUBLE)

    def tips_panel(self) -> Panel:
        if not HAS_RICH:
            return None  # type: ignore[return-value]

        text = Text()
        text.append("1. Use 'all' for the full install plan.\n", style="white")
        text.append("2. Use comma selections like 1,3,5.\n", style="white")
        text.append("3. Use dry-run first if you want a preview.\n", style="white")
        text.append("4. Run this inside Kali, Parrot, or WSL for real installs.", style="white")

        return Panel(text, title="Quick Tips", border_style="bright_green", box=DOUBLE)

    def render_dashboard(self) -> None:
        if HAS_RICH:
            self.console.clear()
            self.banner()
            self.console.print()
            self.console.print(Columns([self.system_summary_panel(), self.stats_panel(), self.tips_panel()], expand=True))
            self.console.print()
            self.console.print(self.menu_panel())
            return

        print("LENLU Tools Installer")

    def menu_panel(self) -> Panel:
        if not HAS_RICH:
            return None  # type: ignore[return-value]

        menu = Table.grid(expand=True)
        menu.add_column(style="bold cyan", ratio=1)
        menu.add_column(style="white", ratio=4)

        items = [
            ("1", "📦 Install all available tool packs", "Kali + discovered Parrot packs"),
            ("2", "⚡ Install Kali quick packs", "Default, Large, Everything, Top 10"),
            ("3", "🗂️ Install Kali category packs", "Pick one or more Kali categories"),
            ("4", "🦜 Install Parrot tool packs", "Uses discovered parrot-tools packages"),
            ("5", "� Install Popular Individual Tools", "Select specific tools like Nmap, Burp Suite, etc."),
            ("6", "🔍 Browse catalog", "View the full tool catalog with all individual packages"),
            ("7", "📝 Custom package list / 🔗 GitHub Clone", "Type package names or clone a GitHub repo tool"),
            ("8", "🚀 Run an installed tool", "Execute an installed tool or cloned repo directly"),
            ("9", "💾 Export plan only", "Save a JSON plan without installing"),
            ("10", "🔄 Update all installed tools", "Update the system and all installed packages"),
            ("11", "🆙 Update LENLU Tools Installer", "Pull the latest version of this script via git"),
            ("12", "❌ Quit", "Exit the installer"),
        ]

        for index, label, description in items:
            menu.add_row(f"[{index}]", f"{label}\n[dim]{description}[/dim]")

        return Panel(menu, title="Main Menu", border_style="bright_yellow", box=DOUBLE)

    def show_catalog(self) -> None:
        if HAS_RICH:
            self.console.print(Panel.fit("Kali tool groups", border_style="cyan", box=ROUNDED))
            self.console.print(self.catalog_table("Kali Quick Packs", KALI_QUICK_PACKS.values()))
            self.console.print()
            self.console.print(self.catalog_table("Kali Category Packs", KALI_CATEGORY_PACKS.values()))
            self.console.print()
            self.console.print(self.parrot_catalog_panel())
            self.console.print()
            self.console.print(self.catalog_table("Popular Individual Tools", INDIVIDUAL_TOOLS.values()))
            return

        print("Kali and Parrot package catalog")

    def catalog_table(self, title: str, groups: Iterable[PackageGroup]) -> Table:
        table = Table(title=title, box=DOUBLE, border_style="bright_cyan", show_lines=True)
        table.add_column("Name", style="bold cyan")
        table.add_column("Package(s)", style="white")
        table.add_column("Description", style="dim white")

        for group in groups:
            table.add_row(group.title, ", ".join(group.packages), group.description)

        return table

    def parrot_catalog_panel(self) -> Panel:
        if not HAS_RICH:
            return None  # type: ignore[return-value]

        table = Table(title="Parrot Tool Packs", box=DOUBLE, border_style="bright_magenta", show_lines=True)
        table.add_column("Name", style="bold magenta")
        table.add_column("Package(s)", style="white")
        table.add_column("Description", style="dim white")

        parrot_packages = self._parrot_packages or []
        if parrot_packages:
            for group in PARROT_FALLBACK_GROUPS.values():
                table.add_row(group.title, ", ".join(group.packages), group.description)

            extra = [pkg for pkg in parrot_packages if pkg not in {p for group in PARROT_FALLBACK_GROUPS.values() for p in group.packages}]
            for package in extra:
                table.add_row(package, package, "Discovered from apt-cache search")
        else:
            table.add_row("No Parrot packages discovered", "parrot-tools-full, parrot-tools-top10", "Fallback names only")

        return Panel(table, border_style="bright_magenta", box=DOUBLE)

    def all_known_packages(self) -> list[str]:
        packages: list[str] = []
        for group in list(KALI_QUICK_PACKS.values()) + list(KALI_CATEGORY_PACKS.values()) + list(INDIVIDUAL_TOOLS.values()):
            packages.extend(group.packages)
        packages.extend([package for group in PARROT_FALLBACK_GROUPS.values() for package in group.packages])
        packages.extend(self._parrot_packages or [])
        return sorted(set(packages))

    def collect_packages_from_groups(self, groups: Sequence[PackageGroup]) -> list[str]:
        packages: list[str] = []
        for group in groups:
            packages.extend(group.packages)
        return sorted(set(packages))

    def parse_multi_selection(self, raw_value: str, total_options: int) -> list[int]:
        cleaned = raw_value.strip().lower()
        if cleaned in {"all", "*"}:
            return list(range(1, total_options + 1))

        indices: list[int] = []
        for chunk in raw_value.split(","):
            part = chunk.strip()
            if not part:
                continue

            if "-" in part:
                start_text, end_text = part.split("-", 1)
                start = int(start_text.strip())
                end = int(end_text.strip())
                for index in range(start, end + 1):
                    indices.append(index)
                continue

            indices.append(int(part))

        validated: list[int] = []
        for index in indices:
            if 1 <= index <= total_options:
                validated.append(index)

        return sorted(set(validated))

    def selection_menu(self, title: str, groups: Sequence[PackageGroup]) -> list[PackageGroup]:
        if not groups:
            self.warn("No groups available for this menu.")
            return []

        if HAS_RICH:
            selection_table = Table(title=title, box=DOUBLE, border_style="bright_yellow", show_lines=True)
            selection_table.add_column("#", style="bold cyan", width=4)
            selection_table.add_column("Group", style="bold white")
            selection_table.add_column("Package(s)", style="white")
            selection_table.add_column("Description", style="dim white")

            for index, group in enumerate(groups, start=1):
                selection_table.add_row(str(index), group.title, ", ".join(group.packages), group.description)

            self.console.print(selection_table)
        else:
            for index, group in enumerate(groups, start=1):
                print(f"{index}. {group.title} - {', '.join(group.packages)}")

        while True:
            raw = Prompt.ask("Select items (all, 1,3,5-7)", default="all")
            try:
                selected_indices = self.parse_multi_selection(raw, len(groups))
                return [groups[index - 1] for index in selected_indices]
            except ValueError:
                self.warn("Invalid selection. Use numbers, ranges, or all.")

    def build_install_command(self, packages: Sequence[str]) -> str:
        if self.backend == "windows":
            commands = [f"winget install --accept-package-agreements --accept-source-agreements --exact --id {shlex.quote(package)}" for package in packages]
            return " && ".join(commands)

        quoted_packages = " ".join(shlex.quote(package) for package in packages)
        prefix = self.linux_prefix()
        return f"{prefix}apt update && {prefix}apt full-upgrade -y && {prefix}apt install -y {quoted_packages}"

    def preview_plan(self, title: str, packages: Sequence[str]) -> str:
        packages = sorted(set(packages))
        plan = {
            "name": title,
            "created_at": datetime.now().isoformat(),
            "backend": self.backend,
            "target_distro": self.target_distro,
            "package_count": len(packages),
            "packages": list(packages),
            "command": self.build_install_command(packages),
        }

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plan_path = self.plans_dir / f"{title.replace(' ', '-').lower()}-{stamp}.json"
        plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
        self.log(f"Saved plan {plan_path}")

        if HAS_RICH:
            self.console.print(
                Panel.fit(
                    Text(f"{title}\n{len(packages)} unique package(s) prepared", style="bold white"),
                    title="Install Plan",
                    border_style="bright_green",
                    box=ROUNDED,
                )
            )
            self.console.print(Syntax(plan["command"], "bash", theme="monokai", line_numbers=False))
        else:
            print(title)
            print(plan["command"])

        return str(plan_path)

    def execute_install(self, title: str, packages: Sequence[str]) -> None:
        packages = sorted(set(packages))
        if not packages:
            self.warn("No packages were selected.")
            return

        self.preview_plan(title, packages)

        if self.dry_run or self.list_only:
            self.info("Dry-run mode active; no installation will be executed.")
            return

        if self.backend == "manual":
            self.warn("No apt-capable shell was detected.")
            self.info("Open Kali, Parrot, or WSL and paste the command above.")
            return

        if not Confirm.ask("Proceed with installation", default=False):
            self.warn("Installation cancelled.")
            return

        self.section("Installing packages")
        self.info("This can take a while on a full tool set.")

        self.info(f"Workspace install folder: {self.workspace_install_path()}")

        if self.backend == "windows":
            command = self.build_install_command(packages)
            steps = [
                ("Installing via winget", command)
            ]
        else:
            update_command = f"{self.linux_prefix()}apt update"
            upgrade_command = f"{self.linux_prefix()}apt full-upgrade -y"
            install_command = f"{self.linux_prefix()}apt install -y {' '.join(shlex.quote(package) for package in packages)}"
            steps = [
                ("Updating package index", update_command),
                ("Upgrading the system", upgrade_command),
                ("Installing selected tool packs", install_command),
            ]

        for label, command in steps:
            if HAS_RICH:
                with self.console.status(f"[bold cyan]{label}...[/bold cyan]", spinner="dots"):
                    self.run_os_command(command)
            else:
                print(label)
                self.run_os_command(command)

        self.success("Installation finished.")

    def info(self, message: str) -> None:
        if HAS_RICH:
            self.console.print(f"[bold cyan][INFO][/bold cyan] {message}")
        else:
            print(f"[INFO] {message}")
        self.log(message)

    def success(self, message: str) -> None:
        if HAS_RICH:
            self.console.print(f"[bold green][OK][/bold green] {message}")
        else:
            print(f"[OK] {message}")
        self.log(message)

    def warn(self, message: str) -> None:
        if HAS_RICH:
            self.console.print(f"[bold yellow][WARN][/bold yellow] {message}")
        else:
            print(f"[WARN] {message}")
        self.log(message)

    def section(self, title: str) -> None:
        if HAS_RICH:
            self.console.print(Panel.fit(title, border_style="bright_blue", box=ROUNDED))
        else:
            print(title)

    def handle_all(self) -> None:
        packages = self.all_known_packages()
        self.execute_install("all-tool-packs", packages)

    def handle_kali_quick(self) -> None:
        groups = self.selection_menu("Kali quick packs", list(KALI_QUICK_PACKS.values()))
        self.execute_install("kali-quick-packs", self.collect_packages_from_groups(groups))

    def handle_kali_categories(self) -> None:
        groups = self.selection_menu("Kali category packs", list(KALI_CATEGORY_PACKS.values()))
        self.execute_install("kali-category-packs", self.collect_packages_from_groups(groups))

    def handle_parrot(self) -> None:
        groups = [
            PackageGroup(title=package, packages=(package,), description="Discovered Parrot tool pack")
            for package in self.load_parrot_packages()
        ]

        if not groups:
            groups = list(PARROT_FALLBACK_GROUPS.values())

        selected = self.selection_menu("Parrot tool packs", groups)
        self.execute_install("parrot-tool-packs", self.collect_packages_from_groups(selected))

    def handle_individual_tools(self) -> None:
        groups = self.selection_menu("Popular Individual Tools", list(INDIVIDUAL_TOOLS.values()))
        self.execute_install("individual-tools", self.collect_packages_from_groups(groups))

    def handle_custom(self) -> None:
        raw = Prompt.ask("Enter package names or a GitHub repo URL (comma separated)", default="")
        items = [item.strip() for item in raw.split(",") if item.strip()]
        
        packages_to_install = []
        
        for item in items:
            if item.startswith("http://github.com/") or item.startswith("https://github.com/"):
                self.section(f"Downloading from GitHub: {item}")
                repo_name = item.rstrip("/").split("/")[-1]
                if repo_name.endswith(".git"):
                    repo_name = repo_name[:-4]
                
                target_dir = self.downloads_dir / repo_name
                if target_dir.exists():
                    self.warn(f"Directory {target_dir} already exists. Skipping clone.")
                    continue
                    
                clone_cmd = f"git clone {shlex.quote(item)} {shlex.quote(str(target_dir))}"
                self.info(f"Cloning to {target_dir}...")
                
                # We always clone to our local OS directory first
                if platform.system() == "Windows":
                    subprocess.run(clone_cmd, shell=True, check=False)
                else:
                    self.run_os_command(clone_cmd)
                    
                self.success(f"Successfully downloaded {repo_name} to {target_dir}")
            else:
                packages_to_install.append(item)
                
        if packages_to_install:
            self.execute_install("custom-packages", packages_to_install)

    def handle_run_tool(self) -> None:
        self.section("Run an Installed Tool")
        if HAS_RICH:
            self.console.print("[dim]Enter the command name of the tool (e.g. 'nmap', 'wireshark', or a cloned repo name in downloads/)[/dim]")
        
        tool_name = Prompt.ask("Tool Command") if HAS_RICH else input("Tool Command: ").strip()
        if not tool_name:
            return
            
        # Check if it's a cloned repo
        local_dir = self.downloads_dir / tool_name
        if local_dir.is_dir():
            self.info(f"Navigating to cloned repository: {local_dir}")
            cmd_prefix = f"cd {shlex.quote(str(local_dir))} && "
            
            if platform.system() == "Windows":
                # Spawning a sub-shell in the directory
                self.info("Opening a sub-shell. Type 'exit' to return to LENLU.")
                subprocess.run(f"cmd.exe /k cd /d {shlex.quote(str(local_dir))}", shell=True)
            else:
                self.run_os_command(f"{cmd_prefix} bash")
            return

        self.info(f"Running '{tool_name}' directly... (Press Ctrl+C to stop it)")
        try:
            if platform.system() == "Windows":
                subprocess.run(tool_name, shell=True)
            else:
                self.run_os_command(tool_name)
        except Exception as e:
            self.warn(f"Failed to run '{tool_name}'. Ensure it's installed. Error: {e}")

    def handle_export(self) -> None:
        packages = self.all_known_packages()
        plan_path = self.preview_plan("export-only-plan", packages)
        self.success(f"Plan exported to {plan_path}")

    def handle_install_to_folder(self) -> None:
        self.section("Install to Workspace Folder")
        self.console.print("[dim]Choose tools and they will be installed or planned inside the LENLU workspace only.[/dim]") if HAS_RICH else None
        groups = self.selection_menu("Install Tools", list(INDIVIDUAL_TOOLS.values()) + list(KALI_QUICK_PACKS.values()) + list(KALI_CATEGORY_PACKS.values()) + list(PARROT_FALLBACK_GROUPS.values()))
        packages = self.collect_packages_from_groups(groups)
        self.execute_install("workspace-tools", packages)

    def handle_update_all_tools(self) -> None:
        if not Confirm.ask("Proceed with updating all system packages?", default=False):
            return
            
        self.section("Updating all installed tools")
        if self.backend == "windows":
            command = "winget upgrade --all --accept-package-agreements --accept-source-agreements"
            step_name = "Upgrading via winget"
        else:
            command = f"{self.linux_prefix()}apt update && {self.linux_prefix()}apt full-upgrade -y"
            step_name = "Upgrading via apt"

        self.info(f"Updating tools only within {self.workspace_install_path()}")

        if HAS_RICH:
            with self.console.status(f"[bold cyan]{step_name}...[/bold cyan]", spinner="dots"):
                self.run_os_command(command)
        else:
            print(f"{step_name}...")
            self.run_os_command(command)
            
        self.success("System update finished.")

    def handle_update_installer(self) -> None:
        self.section("Updating LENLU Tools Installer")
        if not Confirm.ask("Run 'git pull' to update the tool repository?", default=False):
            return
            
        try:
            result = subprocess.run(["git", "pull"], cwd=self.script_dir.parent, capture_output=True, text=True, check=True)
            self.success("Updated successfully.")
            self.info(result.stdout)
        except subprocess.CalledProcessError as e:
            self.warn("Failed to update tool via git. Make sure git is installed and this is a git repository.")
            self.info(e.stderr or e.stdout)
        except Exception as e:
            self.warn(f"Failed to update tool: {e}")

    def handle_protected_edit(self) -> None:
        self.ensure_edit_access()
        self.success("Edit access granted.")
        self.info("No source secret is stored in the repository.")

    def run(self) -> None:
        self.ensure_workspace()

        if self.list_only:
            self.banner()
            self.show_catalog()
            return

        while True:
            self.render_dashboard()

            if HAS_RICH:
                choice = Prompt.ask(
                    "Choose an option",
                    choices=[str(i) for i in range(1, 14)],
                    default="1",
                )
            else:
                choice = input("Choose an option [1-13]: ").strip() or "1"

            if choice == "1":
                self.handle_all()
                self.pause()
            elif choice == "2":
                self.handle_kali_quick()
                self.pause()
            elif choice == "3":
                self.handle_kali_categories()
                self.pause()
            elif choice == "4":
                self.handle_parrot()
                self.pause()
            elif choice == "5":
                self.handle_individual_tools()
                self.pause()
            elif choice == "6":
                self.show_catalog()
                self.pause()
            elif choice == "7":
                self.handle_install_to_folder()
                self.pause()
            elif choice == "8":
                self.handle_custom()
                self.pause()
            elif choice == "9":
                self.handle_run_tool()
                self.pause()
            elif choice == "10":
                self.handle_export()
                self.pause()
            elif choice == "11":
                self.handle_update_all_tools()
                self.pause()
            elif choice == "12":
                self.handle_update_installer()
                self.pause()
            elif choice == "13":
                self.handle_protected_edit()
                self.pause()
            elif choice == "14":
                self.success("Exiting LENLU Tools Installer.")
                break
            else:
                self.warn("Invalid option.")
                self.pause()

    def pause(self) -> None:
        if self.dry_run or self.list_only or self.non_interactive:
            return

        if HAS_RICH:
            self.console.input("Press Enter to continue")
        else:
            input("Press Enter to continue")
            
        os.system("cls" if os.name == "nt" else "clear")


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LENLU Tools Installer for Kali Linux and Parrot OS")
    parser.add_argument("--list-only", action="store_true", help="Show catalog and exit")
    parser.add_argument("--dry-run", action="store_true", help="Preview commands without installing")
    parser.add_argument("--all", action="store_true", help="Preview or install all known packages")
    parser.add_argument("--kali", action="store_true", help="Install from Kali quick packs")
    parser.add_argument("--parrot", action="store_true", help="Install Parrot tool packs")
    parser.add_argument("--custom", nargs="*", help="Custom package names")
    parser.add_argument("--export", action="store_true", help="Export a JSON plan only")
    return parser


def main() -> int:
    args = build_argument_parser().parse_args()
    installer = LenluToolsInstaller(
        dry_run=args.dry_run,
        list_only=args.list_only,
        non_interactive=bool(args.all or args.kali or args.parrot or args.custom or args.export),
    )

    if args.list_only:
        installer.run()
        return 0

    if args.all:
        installer.ensure_workspace()
        installer.handle_all()
        return 0

    if args.kali:
        installer.ensure_workspace()
        installer.handle_kali_quick()
        return 0

    if args.parrot:
        installer.ensure_workspace()
        installer.handle_parrot()
        return 0

    if args.custom is not None and len(args.custom) > 0:
        installer.ensure_workspace()
        installer.execute_install("custom-packages", args.custom)
        return 0

    if args.export:
        installer.ensure_workspace()
        installer.handle_export()
        return 0

    installer.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

