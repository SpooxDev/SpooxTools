# SpooxOptimizer

<p align="center">
  <b>Windows maintenance console with a human face.</b><br>
  One file. No ads. No bundled software. No telemetry.
</p>

<p align="center">
  by <b>SpooxDev</b> · <a href="https://t.me/spooxydev">t.me/spooxydev</a>
</p>

---

## Overview

SpooxOptimizer is a black-and-white Windows console toolkit for health checks,
disk cleanup, network and latency tuning, PC optimization, game profiles and
Windows repair.

| | |
|---|---|
| **Platform** | Windows 10 / 11 |
| **Interface** | Russian / English, auto-detected on first run |
| **Executable** | `SpooxOptimizer.exe` — no Python required |
| **Source** | Single file: `SpooxOptimizer.py` |
| **Dependencies** | `rich` (auto-installed when running from source) |
| **Data folder** | `%LOCALAPPDATA%\SpooxOptimizer` |
| **Version** | 1.2.1 |
| **License** | MIT |

---

## Features

| Section | What it does |
|---|---|
| **System health** | 0–100 score: system disk, RAM, temp files, pending reboot, Defender, Windows build, admin rights. Actionable recommendations. |
| **Disk cleanup** | User/Windows temp, update cache, Delivery Optimization, thumbnails, browser caches, dumps, logs, Prefetch, Recycle Bin. Select by number, range or `all`, then get a per-category report. |
| **Network & IP** | Adapter list, DNS flush, DHCP renew, DNS presets (Cloudflare, Google, Quad9, AdGuard), static IP, return to DHCP, Winsock reset. |
| **Ping optimization** | 14 network stages. Measures 3 hosts with average, min, max, jitter, loss and a quality grade. Shows the before/after delta after applying. |
| **PC optimization** | 56 reversible stages in 5 groups. Presets: safe, aggressive. Apply or revert by number, range, `all`, `safe`. |
| **Game profiles** | Fortnite Ping, Fortnite Full method, CS2, Valorant, Apex Legends, Dota 2, Minecraft and Universal max performance. Each profile lists its stages and in-game tips. |
| **Windows repair** | DISM CheckHealth / ScanHealth / RestoreHealth / StartComponentCleanup, SFC, `chkdsk /scan`, Windows Update reset, restore point. |
| **Logs** | Every action is written to `%LOCALAPPDATA%\SpooxOptimizer\logs`. |

---

## 56 optimization stages

Each stage stores its original value in `optimizer_backup.json`. Reverting a
stage restores the old value or removes the value that was created.

| Group | Stages | Examples |
|---|---:|---|
| Network | 14 | Nagle, delayed ACK, network throttling, QoS reservation, TCP timestamps, ECN, RSS, chimney, NetDMA, retransmissions, DNS/ARP cache |
| Power / CPU | 12 | High performance plan, USB suspend, PCIe ASPM, core parking, CPU minimum state, disk sleep, hibernation, Fast Startup, Game Mode, Game DVR, foreground priority, Power Throttling |
| Services | 10 | SysMain, Windows Search, Print Spooler, Fax, Xbox services, Remote Registry, telemetry, error reporting, Delivery Optimization |
| System | 10 | Telemetry policy, Windows tips, background apps, search highlights, Widgets, Chat, Copilot, visual effects |
| Interface | 10 | Window/taskbar animations, Aero Peek, thumbnails, mouse acceleration, keyboard repeat, menu delay, drag outline, web search, Game Bar tips |

### Presets

| Preset | Stages | Intended use |
|---|---:|---|
| **Safe** | 50 | Low-risk stages only. Good first run. |
| **Aggressive** | 56 | Everything, including high-risk CPU and service stages. Read the warnings. |
| **Manual** | Any | Pick numbers or ranges, for example `1-14,23,25`. |
| **Revert** | Any | Restore original values per stage or revert everything applied. |

> A reboot is recommended after applying power, service and system stages.

---

## Game profiles

| Profile | Focus | Stages |
|---|---|---:|
| Fortnite — Ping | Network and latency only | 18 |
| Fortnite — Full method | Ping + power + services + system + input | 56 |
| CS2 | Raw input, low latency, stable frame time | 32 |
| Valorant | Competitive shooter latency | 31 |
| Apex Legends | Frame-time stability | 31 |
| Dota 2 | CPU-bound stability | 29 |
| Minecraft | CPU/Java friendly, less background load | 24 |
| Universal max performance | Safe stages plus useful risky stages | 37 |

---

## Install and run

### Ready-to-use EXE

Run:

```text
SpooxOptimizer.exe
```

No Python installation is needed. Right-click → **Run as administrator** for
system-wide stages, cleanup and repair.

### From source

```bash
python SpooxOptimizer.py
```

If `rich` is missing, SpooxOptimizer runs `pip install --upgrade rich`
automatically and continues.

---

## CLI flags

| Flag | Description |
|---|---|
| `--lang {ru,en}` | Force interface language |
| `--dry-run` | Show what would be applied without changing anything |
| `--yes` | Answer yes to confirmations (automation) |
| `--demo` | Run a health check and exit |
| `--version` | Print version |

Examples:

```bash
python SpooxOptimizer.py --lang en --demo
python SpooxOptimizer.py --lang ru --dry-run
```

---

## Build the EXE

```bash
python -m PyInstaller --noconfirm --clean --onefile --console ^
  --name SpooxOptimizer --distpath . --workpath build --specpath . ^
  SpooxOptimizer.py
```

The result is `SpooxOptimizer.exe` in the current folder.

---

## Safety and reversibility

| Protection | How it works |
|---|---|
| Confirmation | Every destructive or risky action asks first |
| Dry run | `--dry-run` previews stage counts and writes nothing |
| Backups | Registry values, service start modes and power scheme are saved before changes |
| Verification | Values are read back after writing; failed writes are reported |
| Logging | Every action is appended to a daily log file |
| No telemetry | The program never sends data anywhere |

> System changes are made at your own risk. Create a restore point before
> repair operations. The author is not responsible for data loss or instability.

---

## Project layout

```text
spoox-github/
├── README.md            # this file
├── SpooxOptimizer.py    # application source
└── SpooxOptimizer.exe   # built executable
```
