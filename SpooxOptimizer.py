#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SpooxOptimizer — Windows optimization console
by SpooxDev · t.me/spooxydev

One file. No ads, no bundles, no telemetry. Every risky action is confirmed,
logged and (where possible) reversible.

Usage:
    python SpooxOptimizer.py
    python SpooxOptimizer.py --lang en
    python SpooxOptimizer.py --lang ru --dry-run
    python SpooxOptimizer.py --demo
"""

from __future__ import annotations

import argparse
import ctypes
import glob
import ipaddress
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

if sys.platform == "win32":
    import winreg

try:
    from rich import box
    from rich.align import Align
    from rich.console import Console, Group
    from rich.live import Live
    from rich.panel import Panel
    from rich.progress import (
        BarColumn,
        Progress,
        SpinnerColumn,
        TextColumn,
        TimeElapsedColumn,
    )
    from rich.prompt import Confirm, Prompt
    from rich.table import Table
    from rich.text import Text
except ImportError:  # pragma: no cover
    print("Required library 'rich' is missing. Installing it automatically...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--upgrade", "rich"],
            stdout=subprocess.DEVNULL,
        )
    except Exception as exc:
        print(f"Automatic install failed: {exc}\n\nInstall manually:\n\n    pip install rich\n")
        raise SystemExit(1)
    from rich import box
    from rich.align import Align
    from rich.console import Console, Group
    from rich.live import Live
    from rich.panel import Panel
    from rich.progress import (
        BarColumn,
        Progress,
        SpinnerColumn,
        TextColumn,
        TimeElapsedColumn,
    )
    from rich.prompt import Confirm, Prompt
    from rich.table import Table
    from rich.text import Text

# --------------------------------------------------------------------------- #
#  Constants & globals
# --------------------------------------------------------------------------- #

APP = "SpooxOptimizer"
VERSION = "1.2.1"
BRAND = "SpooxDev"
TELEGRAM = "t.me/spooxydev"
WIN = sys.platform == "win32"
CREATE_NO_WINDOW = 0x08000000
ASSUME_YES = False
DRY = False
LANG = "en"

BASE_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / APP
CONFIG_FILE = BASE_DIR / "config.json"
LOG_DIR = BASE_DIR / "logs"
BACKUP_FILE = BASE_DIR / "latency_backup.json"

_cols = 100
try:
    _size = os.get_terminal_size()
    if _size.columns > 0:
        _cols = _size.columns
except OSError:
    pass

console = Console(highlight=False, width=min(max(_cols, 40), 100))

ACCENT = "bright_white"
ACCENT2 = "white"
OK = "bold bright_white"
WARN = "white"
BAD = "bold white on grey23"
DIM = "grey50"
MID = "grey70"
BORDER = "grey35"

# --------------------------------------------------------------------------- #
#  Translations
# --------------------------------------------------------------------------- #

EN = {
    "app.tagline": "Windows maintenance console",
    "app.admin_yes": "Administrator",
    "app.admin_no": "Standard user",
    "app.nonwindows": "SpooxOptimizer works only on Windows.",
    "lang.title": "Language / Язык",
    "lang.prompt": "Enter 1 or 2",
    "lang.invalid": "Please enter 1 or 2.",
    "lang.saved": "Language saved.",

    "menu.title": "MAIN MENU",
    "menu.disk_free": "System disk free",
    "menu.ram_used": "RAM in use",
    "menu.health": "System health check",
    "menu.cleanup": "Disk cleanup",
    "menu.network": "Network & IP",
    "menu.ping": "Ping optimization",
    "menu.repair": "Windows repair",
    "menu.pcopt": "PC optimization (56 stages)",
    "menu.profiles": "Game profiles",
    "menu.logs": "Logs & reports",
    "menu.settings": "Settings",
    "menu.about": "About",
    "menu.language": "Language / Язык",
    "menu.exit": "Exit",
    "menu.choice": "Select an option",
    "menu.goodbye": "Goodbye. Stay fast.",

    "common.back": "Back",
    "common.cancel": "Cancelled",
    "common.yes": "yes",
    "common.no": "no",
    "common.press_enter": "Press Enter to continue",
    "common.invalid_choice": "Invalid choice. Enter a number from the menu.",
    "common.admin_required": "This action needs administrator rights.",
    "common.elevate_q": "Restart as administrator now?",
    "common.elevating": "Restarting with administrator rights…",
    "common.dry_run": "DRY RUN",
    "common.dry_msg": "Dry run: changes were not applied.",
    "common.done": "Done",
    "common.error": "Error",
    "common.unknown": "unknown",
    "common.days": "d",
    "common.hours": "h",
    "common.minutes": "m",
    "common.skipped": "skipped",
    "common.failed": "failed",
    "common.confirm": "Are you sure?",
    "common.on": "on",
    "common.off": "off",

    "health.title": "SYSTEM HEALTH",
    "health.scanning": "Checking disks, memory, updates and protection…",
    "health.metric": "Metric",
    "health.value": "Value",
    "health.status": "Status",
    "health.ok": "OK",
    "health.warn": "Attention",
    "health.bad": "Problem",
    "health.disk": "System disk free",
    "health.ram": "RAM in use",
    "health.windows": "Windows",
    "health.uptime": "Uptime",
    "health.temp": "User temp size",
    "health.reboot": "Pending reboot",
    "health.defender": "Defender real-time",
    "health.admin": "Rights",
    "health.score": "Health score",
    "health.verdict": "Verdict",
    "health.verdict_good": "The system is in good shape.",
    "health.verdict_ok": "Works, but there is room for improvement.",
    "health.verdict_bad": "Several issues need your attention.",
    "health.advice": "Recommendations",
    "health.advice_none": "Nothing to fix — nice.",
    "health.advice_disk": "Free up disk space (Disk cleanup).",
    "health.advice_temp": "Clean temporary files (Disk cleanup).",
    "health.advice_reboot": "Reboot to finish pending updates.",
    "health.advice_defender": "Turn on real-time protection.",
    "health.advice_admin": "Run as administrator for full capabilities.",
    "health.defender_off": "off (or third-party AV)",
    "health.defender_on": "on",

    "clean.title": "DISK CLEANUP",
    "clean.scanning": "Measuring temporary data…",
    "clean.col": "#",
    "clean.cat": "Category",
    "clean.size": "Size",
    "clean.risk": "Risk",
    "clean.note": "Note",
    "clean.low": "low",
    "clean.med": "medium",
    "clean.high": "high",
    "clean.select": "Numbers to clean (e.g. 1,3,5), 'all' or Enter to cancel",
    "clean.invalid": "Nothing selected.",
    "clean.nothing": "Nothing to clean.",
    "clean.confirm": "Delete {size} of temporary data?",
    "clean.running": "Cleaning",
    "clean.deleting": "Deleting",
    "clean.done": "Cleanup finished",
    "clean.freed": "Freed",
    "clean.dry": "Dry run: nothing was deleted.",
    "clean.recycle": "Recycle Bin",
    "clean.report_only": "report only — use Windows Disk Cleanup",
    "clean.selected": "Selected: {size}",
    "clean.report": "Cleanup report",
    "clean.col_freed": "Freed",
    "clean.nothing_selected": "Nothing selected.",
    "clean.range_hint": "Numbers, ranges (1-4) or 'all'.",
    "clean.cat.user_temp": "User temporary files",
    "clean.cat.win_temp": "Windows temporary files",
    "clean.cat.update": "Windows Update cache",
    "clean.cat.delivery": "Delivery Optimization cache",
    "clean.cat.thumbs": "Thumbnail cache",
    "clean.cat.browser": "Browser caches",
    "clean.cat.dumps": "Crash dumps & memory dumps",
    "clean.cat.logs": "Windows log files",
    "clean.cat.prefetch": "Prefetch data",
    "clean.cat.recycle": "Recycle Bin",
    "clean.cat.win_old": "Previous Windows installation",
    "clean.note.usertemp": "safe, apps may recreate files",
    "clean.note.wintemp": "safe, some files may be locked",
    "clean.note.update": "removes downloaded update files",
    "clean.note.delivery": "safe, re-downloaded if needed",
    "clean.note.thumbs": "Explorer will rebuild previews",
    "clean.note.browser": "sign-out not required, caches rebuild",
    "clean.note.dumps": "useful only for debugging crashes",
    "clean.note.logs": "old logs, safe to remove",
    "clean.note.prefetch": "may slow the first launches",
    "clean.note.recycle": "files will be permanently deleted",
    "clean.note.win_old": "removed only via Windows Disk Cleanup",

    "net.title": "NETWORK & IP",
    "net.scanning": "Reading network configuration…",
    "net.none": "No active IPv4 connection found.",
    "net.col_name": "Adapter",
    "net.col_ip": "IP address",
    "net.col_gw": "Gateway",
    "net.col_dns": "DNS",
    "net.menu_details": "Show full details",
    "net.menu_flush": "Flush DNS cache",
    "net.menu_renew": "Renew IP (DHCP)",
    "net.menu_dns": "Set DNS preset",
    "net.menu_static": "Set static IP",
    "net.menu_dhcp": "Return to DHCP (automatic IP)",
    "net.menu_winsock": "Reset Winsock (needs reboot)",
    "net.details": "Details",
    "net.flush_ok": "DNS cache flushed.",
    "net.renew_ok": "IP address renewed.",
    "net.dns_title": "DNS preset",
    "net.dns_pick": "Choose DNS",
    "net.dns_auto": "Automatic (DHCP)",
    "net.dns_set": "DNS servers updated.",
    "net.static_warn": "A wrong static IP can cut off your network. Write down the current values first.",
    "net.static_ip": "IP address",
    "net.static_mask": "Subnet mask",
    "net.static_gw": "Gateway",
    "net.static_dns": "DNS (optional)",
    "net.static_ok": "Static IP applied.",
    "net.dhcp_ok": "Switched back to DHCP.",
    "net.winsock_warn": "Winsock reset removes custom LSP entries and needs a reboot.",
    "net.winsock_ok": "Winsock reset. Reboot to apply.",
    "net.public_ip": "Public IP",
    "net.invalid_ip": "Invalid IP address.",
    "net.failed": "Command failed",
    "net.choose_adapter": "Adapter",
    "net.only_one": "Using the active adapter: {name}",

    "ping.title": "PING OPTIMIZATION",
    "ping.scanning": "Measuring latency…",
    "ping.col_host": "Host",
    "ping.col_avg": "Avg",
    "ping.col_min": "Min",
    "ping.col_max": "Max",
    "ping.col_loss": "Loss",
    "ping.col_jitter": "Jitter",
    "ping.col_quality": "Quality",
    "ping.quality_excellent": "excellent",
    "ping.quality_good": "good",
    "ping.quality_fair": "fair",
    "ping.quality_poor": "poor",
    "ping.unreachable": "no reply",
    "ping.baseline": "Baseline",
    "ping.apply": "Apply low-latency profile",
    "ping.restore": "Restore default network settings",
    "ping.warn": "The profile disables Nagle's algorithm and Windows network throttling. This is reversible, but results depend on your ISP and router.",
    "ping.applied": "Low-latency profile applied.",
    "ping.restored": "Default network settings restored.",
    "ping.no_backup": "No backup found — profile was never applied.",
    "ping.after": "After",
    "ping.delta_title": "RESULT",
    "ping.better": "better",
    "ping.same": "no change",
    "ping.grade": "Verdict",
    "ping.admin": "Applying the profile needs administrator rights.",
    "ping.dry": "Dry run: tweaks were not written.",

    "repair.title": "WINDOWS REPAIR",
    "repair.menu_check": "Check component store (DISM CheckHealth + ScanHealth)",
    "repair.menu_fix": "Repair system files (DISM RestoreHealth + SFC)",
    "repair.menu_disk": "Scan disk for errors (chkdsk /scan)",
    "repair.menu_wu": "Reset Windows Update components",
    "repair.menu_restore": "Create a restore point",
    "repair.menu_component": "Clean component store (DISM StartComponentCleanup)",
    "repair.check_title": "Component store health",
    "repair.component_title": "Component store cleanup",
    "repair.confirm_component": "Clean the component store? It removes superseded updates and can take a while.",
    "repair.component_ok": "Component store cleaned.",
    "repair.fix_title": "System file repair",
    "repair.disk_title": "Disk scan",
    "repair.wu_title": "Windows Update reset",
    "repair.restore_title": "Restore point",
    "repair.running": "Running",
    "repair.confirm_fix": "Repair system files? This can take 10–30 minutes.",
    "repair.confirm_disk": "Scan the system disk now? It can take a while.",
    "repair.confirm_wu": "Reset Windows Update components? Update history will be kept, downloads will be re-created.",
    "repair.restore_ok": "Restore point created.",
    "repair.restore_fail": "Could not create a restore point. System Restore may be disabled.",
    "repair.wu_ok": "Windows Update components reset. Reboot recommended.",
    "repair.reboot_hint": "A reboot is recommended to finish.",
    "repair.done": "Finished",
    "repair.need_admin": "This repair needs administrator rights.",

    "pcopt.title": "PC OPTIMIZATION · 56 STAGES",
    "pcopt.show": "Show all 56 stages",
    "pcopt.apply": "Apply stages by numbers",
    "pcopt.safe": "Apply safe preset",
    "pcopt.aggressive": "Apply aggressive preset",
    "pcopt.revert": "Revert stages by numbers",
    "pcopt.revert_all": "Revert all applied stages",
    "pcopt.stage": "#",
    "pcopt.group": "Group",
    "pcopt.name": "Stage",
    "pcopt.effect": "Effect",
    "pcopt.risk": "Risk",
    "pcopt.status": "State",
    "pcopt.on": "ON",
    "pcopt.off": "off",
    "pcopt.select": "Numbers or ranges (1-56), 'all', 'safe'",
    "pcopt.select_revert": "Numbers or ranges to revert, 'all'",
    "pcopt.confirm": "Apply {n} stage(s)?",
    "pcopt.confirm_all": "Apply all 56 stages? Some are risky — continue?",
    "pcopt.revert_confirm": "Revert {n} stage(s)?",
    "pcopt.revert_all_confirm": "Revert every applied stage?",
    "pcopt.applied": "Applied",
    "pcopt.reverted": "Reverted",
    "pcopt.selected": "Selected stages",
    "pcopt.high_count": "{n} stage(s) are marked high risk.",
    "pcopt.failed": "Failed",
    "pcopt.none": "Nothing selected.",
    "pcopt.admin_hint": "Run as administrator: system-wide stages will fail without it.",
    "pcopt.applied_title": "Applied stages",
    "pcopt.none_applied": "No stages applied yet.",
    "pcopt.effect_high": "high",
    "pcopt.effect_medium": "medium",
    "pcopt.effect_low": "low",
    "pcopt.effect_cosmetic": "cosmetic",
    "pcopt.grp_net": "Network",
    "pcopt.grp_power": "Power",
    "pcopt.grp_services": "Services",
    "pcopt.grp_system": "System",
    "pcopt.grp_ui": "Interface",
    "pcopt.reboot": "Some stages need a reboot to take effect.",

    "profiles.title": "GAME PROFILES",
    "profiles.pick": "Choose a profile",
    "profiles.steps": "Stages in this profile",
    "profiles.tips": "In-game recommendations",
    "profiles.apply": "Apply profile",
    "profiles.confirm": "Apply profile '{name}' ({n} stages)?",
    "profiles.done": "Profile applied.",
    "profiles.revert_hint": "Revert with PC optimization → Revert all.",
    "profiles.need_admin": "Some profile stages need administrator rights.",

    "logs.title": "LOGS & REPORTS",
    "logs.none": "No logs yet.",
    "logs.last": "Latest log",
    "logs.open_dir": "Log folder",
    "logs.path": "Path",
    "logs.empty": "Log is empty.",

    "settings.title": "SETTINGS",
    "settings.lang": "Change language",
    "settings.dry": "Toggle dry-run mode",
    "settings.paths": "Show data folders",
    "settings.saved": "Saved.",
    "settings.dry_now": "Dry-run mode: {state}",

    "about.title": "ABOUT",
    "about.body": "SpooxOptimizer {ver}\nby {brand} · {tg}",
    "about.features": "Why it is different",
    "about.f1": "No ads, no bundled software, no telemetry",
    "about.f2": "Dry-run mode and confirmation for every risky action",
    "about.f3": "Reversible network tweaks with automatic backup",
    "about.f4": "Human-readable results instead of raw logs",
    "about.f5": "One file, works offline, fully open",
    "about.f6": "56 reversible optimization stages and game profiles",
    "about.disclaimer": "System changes are made at your own risk. Create a restore point before repairs.",
    "about.license": "License: MIT",

    "err.ps": "PowerShell is not available.",
    "err.admin": "Administrator rights are required.",
    "log.cleanup": "Cleanup: freed {size}",
    "log.flush": "DNS cache flushed",
    "log.renew": "DHCP renew",
    "log.dns": "DNS set: {dns}",
    "log.static": "Static IP set: {ip}",
    "log.dhcp": "Switched to DHCP",
    "log.ping_on": "Low-latency profile applied",
    "log.ping_off": "Network defaults restored",
    "log.repair": "Repair: {what}",
}

RU = {
    "app.tagline": "консоль обслуживания Windows",
    "app.admin_yes": "Администратор",
    "app.admin_no": "Обычный пользователь",
    "app.nonwindows": "SpooxOptimizer работает только на Windows.",
    "lang.title": "Язык / Language",
    "lang.prompt": "Введите 1 или 2",
    "lang.invalid": "Введите 1 или 2.",
    "lang.saved": "Язык сохранён.",

    "menu.title": "ГЛАВНОЕ МЕНЮ",
    "menu.disk_free": "Свободно на системном диске",
    "menu.ram_used": "Занято ОЗУ",
    "menu.health": "Проверка состояния системы",
    "menu.cleanup": "Очистка диска",
    "menu.network": "Сеть и IP",
    "menu.ping": "Оптимизация пинга",
    "menu.repair": "Ремонт Windows",
    "menu.pcopt": "Оптимизация ПК (56 ступеней)",
    "menu.profiles": "Игровые профили",
    "menu.logs": "Логи и отчёты",
    "menu.settings": "Настройки",
    "menu.about": "О программе",
    "menu.language": "Язык / Language",
    "menu.exit": "Выход",
    "menu.choice": "Выберите пункт",
    "menu.goodbye": "До связи. Держите систему быстрой.",

    "common.back": "Назад",
    "common.cancel": "Отменено",
    "common.yes": "да",
    "common.no": "нет",
    "common.press_enter": "Нажмите Enter, чтобы продолжить",
    "common.invalid_choice": "Неверный выбор. Введите номер пункта из меню.",
    "common.admin_required": "Для этого действия нужны права администратора.",
    "common.elevate_q": "Перезапустить от имени администратора?",
    "common.elevating": "Перезапуск с правами администратора…",
    "common.dry_run": "СУХОЙ ЗАПУСК",
    "common.dry_msg": "Сухой запуск: изменения не применены.",
    "common.done": "Готово",
    "common.error": "Ошибка",
    "common.unknown": "неизвестно",
    "common.days": "д",
    "common.hours": "ч",
    "common.minutes": "м",
    "common.skipped": "пропущено",
    "common.failed": "ошибок",
    "common.confirm": "Вы уверены?",
    "common.on": "вкл",
    "common.off": "выкл",

    "health.title": "СОСТОЯНИЕ СИСТЕМЫ",
    "health.scanning": "Проверяю диски, память, обновления и защиту…",
    "health.metric": "Параметр",
    "health.value": "Значение",
    "health.status": "Статус",
    "health.ok": "Норма",
    "health.warn": "Внимание",
    "health.bad": "Проблема",
    "health.disk": "Свободно на системном диске",
    "health.ram": "Занято оперативной памяти",
    "health.windows": "Windows",
    "health.uptime": "Время работы",
    "health.temp": "Размер временных файлов",
    "health.reboot": "Ожидается перезагрузка",
    "health.defender": "Защита в реальном времени",
    "health.admin": "Права",
    "health.score": "Оценка состояния",
    "health.verdict": "Вердикт",
    "health.verdict_good": "Система в хорошем состоянии.",
    "health.verdict_ok": "Работает, но есть что улучшить.",
    "health.verdict_bad": "Есть проблемы, требующие внимания.",
    "health.advice": "Рекомендации",
    "health.advice_none": "Чинить нечего — отлично.",
    "health.advice_disk": "Освободите место на диске (Очистка диска).",
    "health.advice_temp": "Удалите временные файлы (Очистка диска).",
    "health.advice_reboot": "Перезагрузитесь, чтобы завершить обновления.",
    "health.advice_defender": "Включите защиту в реальном времени.",
    "health.advice_admin": "Запустите от администратора для полных возможностей.",
    "health.defender_off": "выкл (или сторонний антивирус)",
    "health.defender_on": "вкл",

    "clean.title": "ОЧИСТКА ДИСКА",
    "clean.scanning": "Считаю объём временных данных…",
    "clean.col": "№",
    "clean.cat": "Категория",
    "clean.size": "Размер",
    "clean.risk": "Риск",
    "clean.note": "Примечание",
    "clean.low": "низкий",
    "clean.med": "средний",
    "clean.high": "высокий",
    "clean.select": "Номера для очистки (например 1,3,5), 'all' или Enter — отмена",
    "clean.invalid": "Ничего не выбрано.",
    "clean.nothing": "Чистить нечего.",
    "clean.confirm": "Удалить {size} временных данных?",
    "clean.running": "Очистка",
    "clean.deleting": "Удаляю",
    "clean.done": "Очистка завершена",
    "clean.freed": "Освобождено",
    "clean.dry": "Сухой запуск: ничего не удалено.",
    "clean.recycle": "Корзина",
    "clean.report_only": "только отчёт — используйте очистку Windows",
    "clean.selected": "Выбрано: {size}",
    "clean.report": "Отчёт очистки",
    "clean.col_freed": "Освобождено",
    "clean.nothing_selected": "Ничего не выбрано.",
    "clean.range_hint": "Номера, диапазоны (1-4) или 'all'.",
    "clean.cat.user_temp": "Временные файлы пользователя",
    "clean.cat.win_temp": "Временные файлы Windows",
    "clean.cat.update": "Кэш Центра обновления",
    "clean.cat.delivery": "Кэш оптимизации доставки",
    "clean.cat.thumbs": "Кэш эскизов",
    "clean.cat.browser": "Кэши браузеров",
    "clean.cat.dumps": "Дампы падений и памяти",
    "clean.cat.logs": "Логи Windows",
    "clean.cat.prefetch": "Данные Prefetch",
    "clean.cat.recycle": "Корзина",
    "clean.cat.win_old": "Предыдущая установка Windows",
    "clean.note.usertemp": "безопасно, приложения создадут файлы заново",
    "clean.note.wintemp": "безопасно, часть файлов может быть занята",
    "clean.note.update": "удаляет скачанные файлы обновлений",
    "clean.note.delivery": "безопасно, при необходимости скачается снова",
    "clean.note.thumbs": "Проводник пересоздаст превью",
    "clean.note.browser": "выходить из браузеров не нужно, кэш пересоберётся",
    "clean.note.dumps": "нужны только для отладки падений",
    "clean.note.logs": "старые логи, можно удалять",
    "clean.note.prefetch": "может замедлить первые запуски",
    "clean.note.recycle": "файлы будут удалены безвозвратно",
    "clean.note.win_old": "удаляется только через очистку Windows",

    "net.title": "СЕТЬ И IP",
    "net.scanning": "Читаю сетевую конфигурацию…",
    "net.none": "Активное IPv4-подключение не найдено.",
    "net.col_name": "Адаптер",
    "net.col_ip": "IP-адрес",
    "net.col_gw": "Шлюз",
    "net.col_dns": "DNS",
    "net.menu_details": "Показать подробности",
    "net.menu_flush": "Сбросить кэш DNS",
    "net.menu_renew": "Обновить IP (DHCP)",
    "net.menu_dns": "Установить DNS",
    "net.menu_static": "Задать статический IP",
    "net.menu_dhcp": "Вернуться на DHCP (авто IP)",
    "net.menu_winsock": "Сбросить Winsock (нужна перезагрузка)",
    "net.details": "Подробности",
    "net.flush_ok": "Кэш DNS сброшен.",
    "net.renew_ok": "IP-адрес обновлён.",
    "net.dns_title": "DNS-серверы",
    "net.dns_pick": "Выберите DNS",
    "net.dns_auto": "Автоматически (DHCP)",
    "net.dns_set": "DNS-серверы обновлены.",
    "net.static_warn": "Неверный статический IP может отключить сеть. Сначала запишите текущие значения.",
    "net.static_ip": "IP-адрес",
    "net.static_mask": "Маска подсети",
    "net.static_gw": "Шлюз",
    "net.static_dns": "DNS (необязательно)",
    "net.static_ok": "Статический IP применён.",
    "net.dhcp_ok": "Переключено на DHCP.",
    "net.winsock_warn": "Сброс Winsock удалит сторонние LSP-записи и потребует перезагрузки.",
    "net.winsock_ok": "Winsock сброшен. Перезагрузитесь.",
    "net.public_ip": "Публичный IP",
    "net.invalid_ip": "Неверный IP-адрес.",
    "net.failed": "Команда завершилась ошибкой",
    "net.choose_adapter": "Адаптер",
    "net.only_one": "Использую активный адаптер: {name}",

    "ping.title": "ОПТИМИЗАЦИЯ ПИНГА",
    "ping.scanning": "Измеряю задержку…",
    "ping.col_host": "Хост",
    "ping.col_avg": "Средний",
    "ping.col_min": "Мин",
    "ping.col_max": "Макс",
    "ping.col_loss": "Потери",
    "ping.col_jitter": "Джиттер",
    "ping.col_quality": "Качество",
    "ping.quality_excellent": "отлично",
    "ping.quality_good": "хорошо",
    "ping.quality_fair": "средне",
    "ping.quality_poor": "плохо",
    "ping.unreachable": "нет ответа",
    "ping.baseline": "Исходные значения",
    "ping.apply": "Применить профиль низкой задержки",
    "ping.restore": "Вернуть сетевые настройки по умолчанию",
    "ping.warn": "Профиль отключает алгоритм Нейгла и сетевое троттлинг Windows. Всё обратимо, но результат зависит от провайдера и роутера.",
    "ping.applied": "Профиль низкой задержки применён.",
    "ping.restored": "Сетевые настройки по умолчанию восстановлены.",
    "ping.no_backup": "Резервная копия не найдена — профиль не применялся.",
    "ping.after": "После",
    "ping.delta_title": "РЕЗУЛЬТАТ",
    "ping.better": "стало лучше",
    "ping.same": "без изменений",
    "ping.grade": "Вердикт",
    "ping.admin": "Для применения профиля нужны права администратора.",
    "ping.dry": "Сухой запуск: изменения не записаны.",

    "repair.title": "РЕМОНТ WINDOWS",
    "repair.menu_check": "Проверить хранилище компонентов (DISM CheckHealth + ScanHealth)",
    "repair.menu_fix": "Восстановить системные файлы (DISM RestoreHealth + SFC)",
    "repair.menu_disk": "Проверить диск на ошибки (chkdsk /scan)",
    "repair.menu_wu": "Сбросить компоненты Центра обновления",
    "repair.menu_restore": "Создать точку восстановления",
    "repair.menu_component": "Очистить хранилище компонентов (DISM StartComponentCleanup)",
    "repair.check_title": "Состояние хранилища компонентов",
    "repair.component_title": "Очистка хранилища компонентов",
    "repair.confirm_component": "Очистить хранилище компонентов? Будут удалены заменённые обновления, это может занять время.",
    "repair.component_ok": "Хранилище компонентов очищено.",
    "repair.fix_title": "Восстановление системных файлов",
    "repair.disk_title": "Проверка диска",
    "repair.wu_title": "Сброс Центра обновления",
    "repair.restore_title": "Точка восстановления",
    "repair.running": "Выполняется",
    "repair.confirm_fix": "Восстанавливать системные файлы? Это может занять 10–30 минут.",
    "repair.confirm_disk": "Проверить системный диск сейчас? Это может занять время.",
    "repair.confirm_wu": "Сбросить компоненты Центра обновления? История сохранится, загрузки будут созданы заново.",
    "repair.restore_ok": "Точка восстановления создана.",
    "repair.restore_fail": "Не удалось создать точку восстановления. Возможно, восстановление системы отключено.",
    "repair.wu_ok": "Компоненты Центра обновления сброшены. Рекомендуется перезагрузка.",
    "repair.reboot_hint": "Для завершения рекомендуется перезагрузка.",
    "repair.done": "Готово",
    "repair.need_admin": "Для этого ремонта нужны права администратора.",

    "pcopt.title": "ОПТИМИЗАЦИЯ ПК · 56 СТУПЕНЕЙ",
    "pcopt.show": "Показать все 56 ступеней",
    "pcopt.apply": "Применить ступени по номерам",
    "pcopt.safe": "Применить безопасный пресет",
    "pcopt.aggressive": "Применить агрессивный пресет",
    "pcopt.revert": "Откатить ступени по номерам",
    "pcopt.revert_all": "Откатить все применённые ступени",
    "pcopt.stage": "№",
    "pcopt.group": "Группа",
    "pcopt.name": "Ступень",
    "pcopt.effect": "Эффект",
    "pcopt.risk": "Риск",
    "pcopt.status": "Статус",
    "pcopt.on": "ВКЛ",
    "pcopt.off": "выкл",
    "pcopt.select": "Номера или диапазоны (1-56), 'all', 'safe'",
    "pcopt.select_revert": "Номера или диапазоны для отката, 'all'",
    "pcopt.confirm": "Применить ступеней: {n}?",
    "pcopt.confirm_all": "Применить все 56 ступеней? Часть из них рискованная — продолжить?",
    "pcopt.revert_confirm": "Откатить ступеней: {n}?",
    "pcopt.revert_all_confirm": "Откатить все применённые ступени?",
    "pcopt.applied": "Применено",
    "pcopt.reverted": "Откачено",
    "pcopt.selected": "Выбрано ступеней",
    "pcopt.high_count": "Ступеней с высоким риском: {n}.",
    "pcopt.failed": "Ошибок",
    "pcopt.none": "Ничего не выбрано.",
    "pcopt.admin_hint": "Запустите от администратора: системные ступени без этого не применятся.",
    "pcopt.applied_title": "Применённые ступени",
    "pcopt.none_applied": "Пока ничего не применено.",
    "pcopt.effect_high": "высокий",
    "pcopt.effect_medium": "средний",
    "pcopt.effect_low": "низкий",
    "pcopt.effect_cosmetic": "косметика",
    "pcopt.grp_net": "Сеть",
    "pcopt.grp_power": "Питание",
    "pcopt.grp_services": "Службы",
    "pcopt.grp_system": "Система",
    "pcopt.grp_ui": "Интерфейс",
    "pcopt.reboot": "Части ступеней нужна перезагрузка, чтобы заработать.",

    "profiles.title": "ИГРОВЫЕ ПРОФИЛИ",
    "profiles.pick": "Выберите профиль",
    "profiles.steps": "Ступени профиля",
    "profiles.tips": "Рекомендации в игре",
    "profiles.apply": "Применить профиль",
    "profiles.confirm": "Применить профиль '{name}' ({n} ступеней)?",
    "profiles.done": "Профиль применён.",
    "profiles.revert_hint": "Откат: Оптимизация ПК → Откатить всё.",
    "profiles.need_admin": "Части профиля нужны права администратора.",

    "logs.title": "ЛОГИ И ОТЧЁТЫ",
    "logs.none": "Логов пока нет.",
    "logs.last": "Последний лог",
    "logs.open_dir": "Папка логов",
    "logs.path": "Путь",
    "logs.empty": "Лог пуст.",

    "settings.title": "НАСТРОЙКИ",
    "settings.lang": "Сменить язык",
    "settings.dry": "Переключить сухой запуск",
    "settings.paths": "Показать папки данных",
    "settings.saved": "Сохранено.",
    "settings.dry_now": "Сухой запуск: {state}",

    "about.title": "О ПРОГРАММЕ",
    "about.body": "SpooxOptimizer {ver}\nот {brand} · {tg}",
    "about.features": "Чем отличается",
    "about.f1": "Без рекламы, навязанных программ и телеметрии",
    "about.f2": "Сухой запуск и подтверждение каждого рискованного действия",
    "about.f3": "Обратимые сетевые твики с автоматическим бэкапом",
    "about.f4": "Понятные результаты вместо сырых логов",
    "about.f5": "Один файл, работает офлайн, полностью открыт",
    "about.f6": "56 обратимых ступеней оптимизации и игровые профили",
    "about.disclaimer": "Изменения системы вы делаете на свой риск. Перед ремонтом создайте точку восстановления.",
    "about.license": "Лицензия: MIT",

    "err.ps": "PowerShell недоступен.",
    "err.admin": "Нужны права администратора.",
    "log.cleanup": "Очистка: освобождено {size}",
    "log.flush": "Кэш DNS сброшен",
    "log.renew": "Обновление DHCP",
    "log.dns": "DNS установлен: {dns}",
    "log.static": "Установлен статический IP: {ip}",
    "log.dhcp": "Переключено на DHCP",
    "log.ping_on": "Применён профиль низкой задержки",
    "log.ping_off": "Сетевые настройки восстановлены",
    "log.repair": "Ремонт: {what}",
}

STR = {"en": EN, "ru": RU}


def t(key: str, **kw) -> str:
    table = STR.get(LANG, EN)
    text = table.get(key) or EN.get(key) or key
    if kw:
        try:
            return text.format(**kw)
        except (KeyError, IndexError):
            return text
    return text


# --------------------------------------------------------------------------- #
#  Helpers
# --------------------------------------------------------------------------- #

def is_admin() -> bool:
    if not WIN:
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin() -> None:
    if not WIN:
        return
    if getattr(sys, "frozen", False):
        target = sys.executable
        params = subprocess.list2cmdline(sys.argv[1:])
    else:
        target = sys.executable
        params = subprocess.list2cmdline([str(Path(__file__).resolve()), *sys.argv[1:]])
    try:
        ctypes.windll.shell32.ShellExecuteW(None, "runas", target, params, None, 1)
    except Exception as exc:
        console.print(f"[{BAD}]{exc}[/]")
    raise SystemExit(0)


def require_admin() -> bool:
    if is_admin():
        return True
    warn_line(t("common.admin_required"))
    if run_confirm("common.elevate_q"):
        relaunch_as_admin()
    return False


def run_confirm(key: str, **kw) -> bool:
    if ASSUME_YES:
        return True
    try:
        return Confirm.ask(t(key, **kw), default=False, console=console)
    except (KeyboardInterrupt, EOFError):
        return False


def run_capture(cmd, timeout: int = 120, ps: bool = False):
    """Run a command and return (code, text)."""
    if not WIN:
        return 1, t("app.nonwindows")
    try:
        if ps:
            shell_cmd = (
                "$OutputEncoding=[Console]::OutputEncoding=[Text.Encoding]::UTF8;"
                + cmd
            )
            full = [
                "powershell", "-NoProfile", "-NonInteractive",
                "-ExecutionPolicy", "Bypass", "-Command", shell_cmd,
            ]
            enc = "utf-8"
        else:
            full = cmd
            enc = "oem"
        proc = subprocess.run(
            full,
            capture_output=True,
            text=True,
            encoding=enc,
            errors="replace",
            timeout=timeout,
            creationflags=CREATE_NO_WINDOW,
        )
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except subprocess.TimeoutExpired:
        return 1, "timeout"
    except Exception as exc:
        return 1, str(exc)


def run_stream(cmd, title: str, ps: bool = False) -> int:
    """Run a command and stream its output into a live panel."""
    if not WIN:
        console.print(t("app.nonwindows"))
        return 1
    if ps:
        shell_cmd = "$OutputEncoding=[Console]::OutputEncoding=[Text.Encoding]::UTF8;" + cmd
        full = ["powershell", "-NoProfile", "-NonInteractive",
                "-ExecutionPolicy", "Bypass", "-Command", shell_cmd]
        enc = "utf-8"
    else:
        full = cmd
        enc = "oem"

    try:
        proc = subprocess.Popen(
            full,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding=enc,
            errors="replace",
            creationflags=CREATE_NO_WINDOW,
        )
    except Exception as exc:
        console.print(Panel(Text(str(exc), style=BAD), border_style=BAD))
        return 1

    tail: list[str] = []
    with Live(console=console, refresh_per_second=8) as live:
        assert proc.stdout is not None
        for raw in proc.stdout:
            line = raw.rstrip()
            if not line:
                continue
            tail.append(line)
            tail = tail[-14:]
            live.update(
                Panel(
                    Text("\n".join(tail), style=MID),
                    title=f"[{ACCENT}]{title}[/]",
                    border_style=BORDER,
                    box=box.ROUNDED,
                )
            )
    proc.wait()
    return proc.returncode


def human_bytes(num: float) -> str:
    num = float(num or 0)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(num) < 1024.0:
            return f"{num:.0f} {unit}" if unit == "B" else f"{num:.1f} {unit}"
        num /= 1024.0
    return f"{num:.1f} PB"


def dir_size(path: str) -> int:
    total = 0
    if not path or not os.path.isdir(path):
        return 0
    try:
        with os.scandir(path) as it:
            for entry in it:
                try:
                    if entry.is_dir(follow_symlinks=False):
                        total += dir_size(entry.path)
                    else:
                        total += entry.stat(follow_symlinks=False).st_size
                except (OSError, PermissionError):
                    continue
    except (OSError, PermissionError):
        return total
    return total


def expand_paths(paths) -> list[str]:
    out: list[str] = []
    for p in paths:
        if not p:
            continue
        p = os.path.expandvars(p)
        if "*" in p or "?" in p:
            out.extend(glob.glob(p))
        else:
            out.append(p)
    return out


def now_stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


def log_action(message: str) -> None:
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(LOG_DIR / f"spoox_{date.today().isoformat()}.log", "a", encoding="utf-8") as fh:
            fh.write(f"[{datetime.now():%H:%M:%S}] {message}\n")
    except OSError:
        pass


def load_config() -> dict:
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_config(cfg: dict) -> None:
    try:
        BASE_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def pause() -> None:
    try:
        console.print(Text(t("common.press_enter"), style=DIM))
        input()
    except (EOFError, KeyboardInterrupt):
        pass


def rule() -> None:
    width = min(console.width or 72, 72)
    console.print(Text("─" * width, style=BORDER))


def section(title: str) -> None:
    console.print()
    console.print(Text(title, style="bold bright_white"))
    rule()


def warn_line(text: str) -> None:
    console.print(Text(f"! {text}", style="bold white"))


def banner() -> None:
    console.print()
    line = Text()
    line.append("SPOOX", style="bold bright_white")
    line.append(" OPTIMIZER", style=MID)
    line.append(f"   v{VERSION}", style=DIM)
    grid = Table.grid(expand=True)
    grid.add_column(no_wrap=True)
    grid.add_column(justify="right", no_wrap=True)
    grid.add_row(line, status_chip())
    console.print(grid)
    console.print(Text(f"{t('app.tagline')}   ·   {BRAND}   ·   {TELEGRAM}", style=DIM))
    rule()
    console.print()


def status_chip() -> Text:
    chip = Text()
    if is_admin():
        chip.append(f"[{t('app.admin_yes')}]", style=OK)
    else:
        chip.append(f"[{t('app.admin_no')}]", style=WARN)
    if DRY:
        chip.append("  ")
        chip.append(f"[{t('common.dry_run')}]", style=DIM)
    return chip


def _quick_line() -> Text:
    try:
        drive = os.environ.get("SystemDrive", "C:") + "\\"
        usage = shutil.disk_usage(drive)
        ram_pct, _ = _memory()
        line = Text()
        line.append(f"{t('menu.disk_free')}: ", style=DIM)
        line.append(human_bytes(usage.free), style=MID)
        line.append("   ·   ", style=BORDER)
        line.append(f"{t('menu.ram_used')}: ", style=DIM)
        line.append(f"{ram_pct:.0f}%", style=MID)
        return line
    except Exception:
        return Text("")


def menu_panel() -> None:
    items = [
        ("1", "menu.health"),
        ("2", "menu.cleanup"),
        ("3", "menu.network"),
        ("4", "menu.ping"),
        ("5", "menu.pcopt"),
        ("6", "menu.profiles"),
        ("7", "menu.repair"),
        ("8", "menu.logs"),
        ("9", "menu.settings"),
        ("10", "menu.about"),
        ("11", "menu.language"),
        ("0", "menu.exit"),
    ]
    console.print(Text(t("menu.title"), style="bold white"))
    if (console.width or 80) >= 72:
        grid = Table.grid(padding=(0, 2), expand=True)
        grid.add_column(justify="right", width=3, no_wrap=True)
        grid.add_column(no_wrap=True)
        grid.add_column(justify="right", width=3, no_wrap=True)
        grid.add_column(no_wrap=True)
        for index in range(0, len(items), 2):
            pair = items[index:index + 2]
            row = []
            for number, key in pair:
                style = DIM if number == "0" else MID
                row.extend([f"[{ACCENT}]{number}[/]", f"[{style}]{t(key)}[/]"])
            while len(row) < 4:
                row.append("")
            grid.add_row(*row)
        console.print(grid)
    else:
        grid = Table.grid(padding=(0, 2))
        grid.add_column(justify="right", width=3)
        grid.add_column()
        for number, key in items:
            style = DIM if number == "0" else MID
            grid.add_row(f"[{ACCENT}]{number}[/]", f"[{style}]{t(key)}[/]")
        console.print(grid)
    console.print()
    quick = _quick_line()
    if quick.plain:
        console.print(quick)
    rule()
    console.print()


def ask_menu() -> str:
    allowed = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "0"]
    while True:
        prompt = f"[{ACCENT2}]{t('menu.choice')}[/]: "
        try:
            raw = console.input(prompt).strip().lower()
        except (KeyboardInterrupt, EOFError):
            raise
        if raw in allowed:
            return raw
        console.print(Text(t("common.invalid_choice"), style=WARN))


# --------------------------------------------------------------------------- #
#  Health check
# --------------------------------------------------------------------------- #

def _memory() -> tuple[float, float]:
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    stat = MEMORYSTATUSEX()
    stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    try:
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
        used_pct = float(stat.dwMemoryLoad)
        total_gb = stat.ullTotalPhys / (1024 ** 3)
        return used_pct, total_gb
    except Exception:
        return 0.0, 0.0


def _uptime_text() -> str:
    try:
        ms = ctypes.windll.kernel32.GetTickCount64()
        seconds = int(ms // 1000)
        days, rem = divmod(seconds, 86400)
        hours, rem = divmod(rem, 3600)
        minutes = rem // 60
        parts = []
        if days:
            parts.append(f"{days}{t('common.days')}")
        if hours:
            parts.append(f"{hours}{t('common.hours')}")
        parts.append(f"{minutes}{t('common.minutes')}")
        return " ".join(parts)
    except Exception:
        return t("common.unknown")


def _pending_reboot() -> bool:
    if not WIN:
        return False
    checks = [
        (r"SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending", None),
        (r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired", None),
        (r"SYSTEM\CurrentControlSet\Control\Session Manager", "PendingFileRenameOperations"),
    ]
    for path, name in checks:
        try:
            if name is None:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path):
                    return True
            else:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                    winreg.QueryValueEx(key, name)
                    return True
        except OSError:
            continue
    return False


def _defender_on() -> bool | None:
    if not WIN:
        return None
    code, out = run_capture(
        "(Get-MpComputerStatus -ErrorAction SilentlyContinue).RealTimeProtectionEnabled",
        timeout=20,
        ps=True,
    )
    low = out.strip().lower()
    if "true" in low:
        return True
    if "false" in low:
        return False
    return None


def _windows_version() -> str:
    try:
        path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
            product = winreg.QueryValueEx(key, "ProductName")[0]
            build = winreg.QueryValueEx(key, "CurrentBuildNumber")[0]
            try:
                display = winreg.QueryValueEx(key, "DisplayVersion")[0]
            except OSError:
                display = ""
        suffix = f" {display}" if display else ""
        return f"{product}{suffix} · {build}"
    except OSError:
        return platform.platform()


def health_scan(wait: bool = True) -> None:
    console.print()
    console.print(Text(t("health.title"), style="bold bright_white"))
    rule()
    with console.status(f"[{MID}]{t('health.scanning')}[/]", spinner="dots"):
        drive = os.environ.get("SystemDrive", "C:") + "\\"
        usage = shutil.disk_usage(drive)
        free_pct = usage.free / usage.total * 100 if usage.total else 0
        ram_pct, ram_total = _memory()
        uptime = _uptime_text()
        temp_size = dir_size(os.environ.get("TEMP", ""))
        reboot = _pending_reboot()
        defender = _defender_on()
        admin = is_admin()

    score = 100
    rows = []

    if free_pct >= 20:
        rows.append((t("health.disk"), f"{free_pct:.0f}% · {human_bytes(usage.free)}", t("health.ok"), OK))
    elif free_pct >= 10:
        rows.append((t("health.disk"), f"{free_pct:.0f}% · {human_bytes(usage.free)}", t("health.warn"), WARN))
        score -= 10
    else:
        rows.append((t("health.disk"), f"{free_pct:.0f}% · {human_bytes(usage.free)}", t("health.bad"), BAD))
        score -= 25

    if ram_pct < 75:
        rows.append((t("health.ram"), f"{ram_pct:.0f}% · {ram_total:.1f} GB", t("health.ok"), OK))
    elif ram_pct < 90:
        rows.append((t("health.ram"), f"{ram_pct:.0f}% · {ram_total:.1f} GB", t("health.warn"), WARN))
        score -= 5
    else:
        rows.append((t("health.ram"), f"{ram_pct:.0f}% · {ram_total:.1f} GB", t("health.bad"), BAD))
        score -= 12

    rows.append((t("health.uptime"), uptime, "", DIM))
    rows.append((t("health.windows"), _windows_version(), "", DIM))

    if temp_size < 2 * 1024 ** 3:
        rows.append((t("health.temp"), human_bytes(temp_size), t("health.ok"), OK))
    elif temp_size < 5 * 1024 ** 3:
        rows.append((t("health.temp"), human_bytes(temp_size), t("health.warn"), WARN))
        score -= 8
    else:
        rows.append((t("health.temp"), human_bytes(temp_size), t("health.bad"), BAD))
        score -= 15

    if reboot:
        rows.append((t("health.reboot"), t("common.yes"), t("health.warn"), WARN))
        score -= 8
    else:
        rows.append((t("health.reboot"), t("common.no"), t("health.ok"), OK))

    if defender is True:
        rows.append((t("health.defender"), t("health.defender_on"), t("health.ok"), OK))
    elif defender is False:
        rows.append((t("health.defender"), t("health.defender_off"), t("health.bad"), BAD))
        score -= 15
    else:
        rows.append((t("health.defender"), t("common.unknown"), "", DIM))

    if admin:
        rows.append((t("health.admin"), t("app.admin_yes"), t("health.ok"), OK))
    else:
        rows.append((t("health.admin"), t("app.admin_no"), t("health.warn"), WARN))
        score -= 3

    table = Table(box=box.SIMPLE_HEAD, expand=True, border_style=BORDER)
    table.add_column(t("health.metric"), style="white")
    table.add_column(t("health.value"), style=MID)
    table.add_column(t("health.status"), justify="right")
    for name, value, status, color in rows:
        table.add_row(name, value, f"[{color}]{status}[/]" if status else "")
    console.print(table)

    score = max(0, min(100, score))
    if score >= 80:
        color, verdict = OK, t("health.verdict_good")
    elif score >= 55:
        color, verdict = WARN, t("health.verdict_ok")
    else:
        color, verdict = BAD, t("health.verdict_bad")

    bar_len = 28
    filled = round(bar_len * score / 100)
    bar = Text()
    bar.append("█" * filled, style="bright_white")
    bar.append("░" * (bar_len - filled), style=BORDER)
    console.print()
    console.print(Text(f"{t('health.score')}: {score}/100", style="bold bright_white"))
    console.print(bar)
    console.print(Text(verdict, style=MID))

    advice = []
    if free_pct < 20:
        advice.append(t("health.advice_disk"))
    if temp_size >= 2 * 1024 ** 3:
        advice.append(t("health.advice_temp"))
    if reboot:
        advice.append(t("health.advice_reboot"))
    if defender is False:
        advice.append(t("health.advice_defender"))
    if not admin:
        advice.append(t("health.advice_admin"))
    lines = advice or [t("health.advice_none")]
    console.print()
    console.print(Text(t("health.advice"), style=DIM))
    for line in lines:
        console.print(Text(f"  - {line}", style=MID))
    log_action(f"Health score {score}/100")
    if wait:
        pause()


# --------------------------------------------------------------------------- #
#  Disk cleanup
# --------------------------------------------------------------------------- #

def cleanup_categories() -> list[dict]:
    windir = os.environ.get("WINDIR", r"C:\Windows")
    local = os.environ.get("LOCALAPPDATA", "")
    appdata = os.environ.get("APPDATA", "")
    temp = os.environ.get("TEMP", "")
    system_drive = os.environ.get("SystemDrive", "C:") + "\\"
    browser_paths = [
        os.path.join(local, r"Google\Chrome\User Data\*\Cache"),
        os.path.join(local, r"Google\Chrome\User Data\*\Code Cache"),
        os.path.join(local, r"Google\Chrome\User Data\*\GPUCache"),
        os.path.join(local, r"Microsoft\Edge\User Data\*\Cache"),
        os.path.join(local, r"Microsoft\Edge\User Data\*\Code Cache"),
        os.path.join(local, r"Microsoft\Edge\User Data\*\GPUCache"),
        os.path.join(local, r"BraveSoftware\Brave-Browser\User Data\*\Cache"),
        os.path.join(appdata, r"Mozilla\Firefox\Profiles\*\cache2"),
        os.path.join(local, r"Yandex\YandexBrowser\User Data\*\Cache"),
        os.path.join(local, r"Opera Software\Opera Stable\Cache"),
    ]
    return [
        dict(id="user_temp", name="clean.cat.user_temp", note="clean.note.usertemp",
             kind="contents", paths=[temp], risk="low"),
        dict(id="win_temp", name="clean.cat.win_temp", note="clean.note.wintemp",
             kind="contents", paths=[os.path.join(windir, "Temp")], risk="low"),
        dict(id="update", name="clean.cat.update", note="clean.note.update",
             kind="contents", paths=[os.path.join(windir, "SoftwareDistribution", "Download")], risk="low"),
        dict(id="delivery", name="clean.cat.delivery", note="clean.note.delivery",
             kind="contents",
             paths=[os.path.join(windir, r"ServiceProfiles\NetworkService\AppData\Local\Microsoft\Windows\DeliveryOptimization\Cache")],
             risk="low"),
        dict(id="thumbs", name="clean.cat.thumbs", note="clean.note.thumbs",
             kind="contents",
             paths=[os.path.join(local, r"Microsoft\Windows\Explorer\thumbcache_*.db")], risk="low"),
        dict(id="browser", name="clean.cat.browser", note="clean.note.browser",
             kind="contents", paths=browser_paths, risk="low"),
        dict(id="dumps", name="clean.cat.dumps", note="clean.note.dumps",
             kind="contents",
             paths=[os.path.join(local, "CrashDumps"),
                    os.path.join(windir, "Minidump"),
                    os.path.join(windir, "MEMORY.DMP")], risk="low"),
        dict(id="logs", name="clean.cat.logs", note="clean.note.logs",
             kind="contents",
             paths=[os.path.join(windir, r"Logs\CBS"),
                    os.path.join(windir, r"Logs\DISM"),
                    os.path.join(windir, r"Logs\WindowsUpdate")], risk="med"),
        dict(id="prefetch", name="clean.cat.prefetch", note="clean.note.prefetch",
             kind="contents", paths=[os.path.join(windir, "Prefetch")], risk="med"),
        dict(id="recycle", name="clean.cat.recycle", note="clean.note.recycle",
             kind="recycle", paths=[], risk="low"),
        dict(id="win_old", name="clean.cat.win_old", note="clean.note.win_old",
             kind="report", paths=[os.path.join(system_drive, "Windows.old")], risk="high"),
    ]


def recycle_size() -> int:
    code, out = run_capture(
        "$s=(Get-ChildItem -LiteralPath 'C:\\$Recycle.Bin' -Force -Recurse "
        "-ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum; if($s){$s}else{0}",
        timeout=60,
        ps=True,
    )
    try:
        return int(float(out.strip().splitlines()[-1]))
    except (ValueError, IndexError):
        return 0


def measure_category(cat: dict) -> int:
    if cat["kind"] == "recycle":
        return recycle_size()
    total = 0
    for path in expand_paths(cat["paths"]):
        try:
            if os.path.isfile(path) or os.path.islink(path):
                total += os.path.getsize(path)
            elif os.path.isdir(path):
                total += dir_size(path)
        except OSError:
            continue
    return total


def _is_protected(path: str) -> bool:
    try:
        resolved = Path(path).resolve()
        return resolved == BASE_DIR.resolve() or BASE_DIR.resolve() in resolved.parents
    except Exception:
        return False


def delete_contents(path: str) -> int:
    freed = 0
    if not path or _is_protected(path):
        return 0
    if os.path.isfile(path) or os.path.islink(path):
        try:
            size = os.path.getsize(path)
            os.unlink(path)
            return size
        except OSError:
            return 0
    if not os.path.isdir(path):
        return 0
    try:
        entries = list(os.scandir(path))
    except OSError:
        return 0
    for entry in entries:
        try:
            if _is_protected(entry.path):
                continue
            if entry.is_dir(follow_symlinks=False):
                size = dir_size(entry.path)
                shutil.rmtree(entry.path, ignore_errors=True)
                freed += size
            else:
                size = entry.stat(follow_symlinks=False).st_size
                os.unlink(entry.path)
                freed += size
        except OSError:
            continue
    return freed


def parse_selection(raw: str, allowed: list[int]) -> set[int]:
    if raw in ("all", "все", "*"):
        return set(allowed)
    selected: set[int] = set()
    for part in re.split(r"[,\s]+", raw.strip()):
        if not part:
            continue
        if "-" in part:
            left, _, right = part.partition("-")
            if left.isdigit() and right.isdigit():
                low, high = sorted((int(left), int(right)))
                selected.update(i for i in allowed if low <= i <= high)
        elif part.isdigit():
            value = int(part)
            if value in allowed:
                selected.add(value)
    return selected


def disk_cleanup() -> None:
    console.print()
    console.print(Text(t("clean.title"), style="bold bright_white"))
    console.print(Text(t("clean.range_hint"), style=DIM))
    rule()
    cats = cleanup_categories()
    with console.status(f"[{MID}]{t('clean.scanning')}[/]", spinner="dots"):
        for cat in cats:
            cat["size"] = measure_category(cat)

    table = Table(box=box.SIMPLE_HEAD, expand=True, border_style=BORDER)
    table.add_column(t("clean.col"), justify="right", width=3)
    table.add_column(t("clean.cat"), style="bold white")
    table.add_column(t("clean.size"), justify="right")
    table.add_column(t("clean.risk"), justify="center")
    table.add_column(t("clean.note"), style=DIM)

    deletable = []
    for index, cat in enumerate(cats, 1):
        risk_key = {"low": "clean.low", "med": "clean.med", "high": "clean.high"}[cat["risk"]]
        risk_style = {"low": MID, "med": WARN, "high": BAD}[cat["risk"]]
        note = t(cat["note"])
        if cat["kind"] == "report":
            note = t("clean.report_only")
        table.add_row(
            str(index),
            t(cat["name"]),
            human_bytes(cat["size"]) if cat["size"] else f"[{DIM}]—[/]",
            f"[{risk_style}]{t(risk_key)}[/]",
            note,
        )
        if cat["kind"] != "report" and cat["size"] > 0:
            deletable.append(index)
    console.print(table)

    if not deletable:
        console.print(f"[{MID}]{t('clean.nothing')}[/]")
        pause()
        return

    raw = Prompt.ask(f"[{ACCENT2}]{t('clean.select')}[/]", default="", console=console).strip().lower()
    if not raw:
        console.print(f"[{DIM}]{t('common.cancel')}[/]")
        pause()
        return

    selected = parse_selection(raw, deletable)
    if not selected:
        console.print(f"[{WARN}]{t('clean.nothing_selected')}[/]")
        pause()
        return

    total_size = sum(cats[i - 1]["size"] for i in selected)
    console.print(Text(t("clean.selected", size=human_bytes(total_size)), style="bold white"))
    if not run_confirm("clean.confirm", size=human_bytes(total_size)):
        console.print(f"[{DIM}]{t('common.cancel')}[/]")
        pause()
        return

    if DRY:
        console.print(Text(t("clean.dry"), style=WARN))
        log_action("Dry run cleanup")
        pause()
        return

    freed_total = 0
    freed_by_cat: list[tuple[int, int]] = []
    with Progress(
        SpinnerColumn(style=MID),
        TextColumn("[progress.description]{task.description}", style=MID),
        BarColumn(complete_style="white", finished_style="white"),
        TextColumn("{task.completed}/{task.total}", style=DIM),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task(t("clean.running"), total=len(selected))
        for idx in sorted(selected):
            cat = cats[idx - 1]
            progress.update(task, description=f"{t('clean.deleting')}: {t(cat['name'])}")
            freed = 0
            if cat["kind"] == "recycle":
                before = cat["size"]
                code, _ = run_capture(
                    "Clear-RecycleBin -Force -ErrorAction SilentlyContinue", timeout=120, ps=True
                )
                freed = before if code == 0 else 0
            else:
                for path in expand_paths(cat["paths"]):
                    freed += delete_contents(path)
            freed_by_cat.append((idx, freed))
            freed_total += freed
            progress.advance(task)

    report = Table(box=box.SIMPLE_HEAD, expand=True, border_style=BORDER)
    report.add_column(t("clean.cat"), style="white")
    report.add_column(t("clean.col_freed"), justify="right", style="bold white")
    for idx, freed in freed_by_cat:
        report.add_row(t(cats[idx - 1]["name"]), human_bytes(freed))
    console.print()
    console.print(Text(t("clean.done"), style="bold bright_white"))
    console.print(report)
    console.print(Text(f"{t('clean.freed')}: {human_bytes(freed_total)}", style="bold bright_white"))
    log_action(t("log.cleanup", size=human_bytes(freed_total)))
    pause()


# --------------------------------------------------------------------------- #
#  Network
# --------------------------------------------------------------------------- #

def get_net_config() -> list[dict]:
    cmd = (
        "Get-NetIPConfiguration | Where-Object { $_.IPv4Address } | ForEach-Object { "
        "$dns = (($_.DNSServer | Where-Object { $_.AddressFamily -eq 2 } | "
        "ForEach-Object { $_.ServerAddresses }) -join ','); "
        "$gw = $_.IPv4DefaultGateway.NextHop; "
        "$_.InterfaceAlias + '|' + $_.IPv4Address.IPAddress + '|' + $gw + '|' + $dns }"
    )
    code, out = run_capture(cmd, timeout=30, ps=True)
    result = []
    for line in out.splitlines():
        parts = line.strip().split("|")
        if len(parts) >= 2 and parts[0] and parts[1]:
            if parts[1].startswith("169.254.") or "Loopback" in parts[0]:
                continue
            result.append(dict(
                name=parts[0],
                ip=parts[1],
                gateway=parts[2] if len(parts) > 2 else "",
                dns=parts[3] if len(parts) > 3 else "",
            ))
    return result


def show_net_table(config: list[dict]) -> None:
    table = Table(box=box.SIMPLE_HEAD, expand=True, border_style=BORDER)
    table.add_column(t("net.col_name"), style="white")
    table.add_column(t("net.col_ip"))
    table.add_column(t("net.col_gw"))
    table.add_column(t("net.col_dns"), style=DIM)
    for item in config:
        table.add_row(item["name"], item["ip"], item["gateway"] or "—", item["dns"] or "—")
    console.print(table)


def public_ip() -> str:
    try:
        import urllib.request
        with urllib.request.urlopen("https://api.ipify.org", timeout=6) as resp:
            return resp.read().decode("utf-8", "replace").strip()
    except Exception:
        return t("common.unknown")


def set_dns(adapter: str, servers: list[str] | None) -> bool:
    if not servers:
        code, _ = run_capture(["netsh", "interface", "ipv4", "set", "dns",
                               f"name={adapter}", "dhcp"], timeout=30)
        return code == 0
    code, _ = run_capture(["netsh", "interface", "ipv4", "set", "dns",
                           f"name={adapter}", "static", servers[0]], timeout=30)
    if code != 0:
        return False
    for idx, server in enumerate(servers[1:], 2):
        run_capture(["netsh", "interface", "ipv4", "add", "dns",
                     f"name={adapter}", server, f"index={idx}"], timeout=30)
    return True


def network_menu() -> None:
    section(t("net.title"))
    with console.status(f"[{MID}]{t('net.scanning')}[/]", spinner="dots"):
        config = get_net_config()
    if not config:
        console.print(f"[{WARN}]{t('net.none')}[/]")
        pause()
        return
    show_net_table(config)

    adapter = config[0]["name"]
    if len(config) > 1:
        names = [c["name"] for c in config]
        adapter = Prompt.ask(
            f"[{ACCENT2}]{t('net.choose_adapter')}[/]",
            choices=names,
            default=names[0],
            console=console,
        )
    else:
        console.print(Text(t("net.only_one", name=adapter), style=DIM))

    while True:
        items = [
            ("1", "net.menu_details"),
            ("2", "net.menu_flush"),
            ("3", "net.menu_renew"),
            ("4", "net.menu_dns"),
            ("5", "net.menu_static"),
            ("6", "net.menu_dhcp"),
            ("7", "net.menu_winsock"),
            ("0", "common.back"),
        ]
        grid = Table.grid(padding=(0, 2))
        grid.add_column(justify="right", width=3)
        grid.add_column()
        for number, key in items:
            grid.add_row(f"[{ACCENT}]{number}[/]", f"[{MID}]{t(key)}[/]")
        console.print()
        console.print(grid)
        choice = Prompt.ask(
            f"[{ACCENT2}]{t('menu.choice')}[/]",
            choices=[i[0] for i in items],
            show_choices=False,
            console=console,
        )

        if choice == "0":
            return

        if choice == "1":
            current = next((c for c in config if c["name"] == adapter), config[0])
            console.print()
            console.print(Text(t("net.details"), style="bold bright_white"))
            body = Text()
            body.append(f"{t('net.col_name')}: ", style=DIM)
            body.append(current["name"] + "\n", style="white")
            body.append(f"{t('net.col_ip')}: ", style=DIM)
            body.append(current["ip"] + "\n", style="white")
            body.append(f"{t('net.col_gw')}: ", style=DIM)
            body.append((current["gateway"] or "—") + "\n", style="white")
            body.append(f"{t('net.col_dns')}: ", style=DIM)
            body.append((current["dns"] or "—") + "\n", style="white")
            body.append(f"{t('net.public_ip')}: ", style=DIM)
            body.append(public_ip(), style="white")
            console.print(body)
            pause()

        elif choice == "2":
            code, out = run_capture(["ipconfig", "/flushdns"], timeout=30)
            if code == 0:
                console.print(f"[{OK}]{t('net.flush_ok')}[/]")
                log_action(t("log.flush"))
            else:
                console.print(f"[{BAD}]{t('net.failed')}: {out.strip()}[/]")
            pause()

        elif choice == "3":
            code, out = run_capture(["ipconfig", "/renew"], timeout=90)
            if code == 0:
                console.print(f"[{OK}]{t('net.renew_ok')}[/]")
                log_action(t("log.renew"))
            else:
                console.print(f"[{BAD}]{t('net.failed')}: {out.strip()[:300]}[/]")
            pause()

        elif choice == "4":
            presets = {
                "1": ("Cloudflare", ["1.1.1.1", "1.0.0.1"]),
                "2": ("Google", ["8.8.8.8", "8.8.4.4"]),
                "3": ("Quad9", ["9.9.9.9", "149.112.112.112"]),
                "4": ("AdGuard", ["94.140.14.14", "94.140.15.15"]),
                "5": (t("net.dns_auto"), None),
            }
            grid = Table.grid(padding=(0, 2))
            grid.add_column(justify="right", width=3)
            grid.add_column()
            for key, (name, servers) in presets.items():
                label = name if servers is None else f"{name}  {', '.join(servers)}"
                grid.add_row(f"[{ACCENT}]{key}[/]", label)
            console.print()
            console.print(Text(t("net.dns_title"), style="bold bright_white"))
            console.print(grid)
            picked = Prompt.ask(
                f"[{ACCENT2}]{t('net.dns_pick')}[/]",
                choices=list(presets),
                default="1",
                console=console,
            )
            name, servers = presets[picked]
            if DRY:
                warn_line(t("common.dry_msg"))
            elif set_dns(adapter, servers):
                console.print(f"[{OK}]{t('net.dns_set')} ({name})[/]")
                log_action(t("log.dns", dns=name))
            else:
                console.print(f"[{BAD}]{t('net.failed')}[/]")
            config = get_net_config() or config
            pause()

        elif choice == "5":
            if not require_admin():
                pause()
                continue
            warn_line(t("net.static_warn"))
            current = next((c for c in config if c["name"] == adapter), config[0])
            ip = Prompt.ask(f"[{ACCENT2}]{t('net.static_ip')}[/]", default=current["ip"], console=console)
            mask = Prompt.ask(f"[{ACCENT2}]{t('net.static_mask')}[/]", default="255.255.255.0", console=console)
            gw = Prompt.ask(f"[{ACCENT2}]{t('net.static_gw')}[/]", default=current["gateway"], console=console)
            dns = Prompt.ask(f"[{ACCENT2}]{t('net.static_dns')}[/]", default=current["dns"].split(",")[0] if current["dns"] else "", console=console)
            try:
                ipaddress.IPv4Address(ip)
                ipaddress.IPv4Address(mask)
                if gw:
                    ipaddress.IPv4Address(gw)
                if dns:
                    ipaddress.IPv4Address(dns)
            except ValueError:
                console.print(f"[{BAD}]{t('net.invalid_ip')}[/]")
                pause()
                continue
            if DRY:
                warn_line(t("common.dry_msg"))
            else:
                code, out = run_capture(
                    ["netsh", "interface", "ipv4", "set", "address",
                     f"name={adapter}", "static", ip, mask, gw],
                    timeout=30,
                )
                if code == 0:
                    if dns:
                        set_dns(adapter, [dns])
                    console.print(f"[{OK}]{t('net.static_ok')}[/]")
                    log_action(t("log.static", ip=ip))
                else:
                    console.print(f"[{BAD}]{t('net.failed')}: {out.strip()[:300]}[/]")
            config = get_net_config() or config
            pause()

        elif choice == "6":
            if not require_admin():
                pause()
                continue
            if DRY:
                warn_line(t("common.dry_msg"))
            else:
                code, out = run_capture(
                    ["netsh", "interface", "ipv4", "set", "address", f"name={adapter}", "dhcp"],
                    timeout=30,
                )
                run_capture(["netsh", "interface", "ipv4", "set", "dns", f"name={adapter}", "dhcp"], timeout=30)
                if code == 0:
                    console.print(f"[{OK}]{t('net.dhcp_ok')}[/]")
                    log_action(t("log.dhcp"))
                else:
                    console.print(f"[{BAD}]{t('net.failed')}: {out.strip()[:300]}[/]")
            config = get_net_config() or config
            pause()

        elif choice == "7":
            if not require_admin():
                pause()
                continue
            warn_line(t("net.winsock_warn"))
            if not run_confirm("common.confirm"):
                continue
            if DRY:
                warn_line(t("common.dry_msg"))
            else:
                code, out = run_capture(["netsh", "winsock", "reset"], timeout=60)
                if code == 0:
                    console.print(f"[{OK}]{t('net.winsock_ok')}[/]")
                    log_action("Winsock reset")
                else:
                    console.print(f"[{BAD}]{t('net.failed')}: {out.strip()[:300]}[/]")
            pause()


# --------------------------------------------------------------------------- #
#  Ping / latency
# --------------------------------------------------------------------------- #

def ping_stats(host: str, count: int = 6) -> dict | None:
    code, out = run_capture(["ping", "-n", str(count), "-w", "1200", host],
                            timeout=count * 4 + 8)
    times = [int(x) for x in re.findall(r"(?:time|время)\s*[=<]\s*(\d+)\s*(?:ms|мс)", out, re.I)]
    if not times:
        return None
    loss_match = re.search(r"(\d+)\s*%\s*(?:loss|потер)", out, re.I)
    loss = int(loss_match.group(1)) if loss_match else max(0, round((count - len(times)) / count * 100))
    jitter = (
        sum(abs(times[i] - times[i - 1]) for i in range(1, len(times))) / (len(times) - 1)
        if len(times) > 1 else 0.0
    )
    return {
        "host": host,
        "avg": sum(times) / len(times),
        "min": min(times),
        "max": max(times),
        "jitter": jitter,
        "loss": loss,
        "times": times,
    }


def _quality_key(avg: float, jitter: float, loss: int) -> str:
    if loss >= 5 or avg >= 150:
        return "ping.quality_poor"
    if loss >= 1 or avg >= 80 or jitter >= 35:
        return "ping.quality_fair"
    if avg >= 40 or jitter >= 15:
        return "ping.quality_good"
    return "ping.quality_excellent"


def ping_table(hosts: list[str], title: str) -> list[dict]:
    results = []
    with console.status(f"[{MID}]{t('ping.scanning')}[/]", spinner="dots"):
        for host in hosts:
            stats = ping_stats(host)
            if stats:
                results.append(stats)
    table = Table(title=title, box=box.SIMPLE_HEAD, border_style=BORDER, expand=True)
    table.add_column(t("ping.col_host"), style="white")
    table.add_column(t("ping.col_avg"), justify="right")
    table.add_column(t("ping.col_min"), justify="right")
    table.add_column(t("ping.col_max"), justify="right")
    table.add_column(t("ping.col_jitter"), justify="right")
    table.add_column(t("ping.col_loss"), justify="right")
    table.add_column(t("ping.col_quality"), justify="right")
    for item in results:
        color = OK if item["avg"] < 40 else WARN if item["avg"] < 100 else BAD
        q_key = _quality_key(item["avg"], item["jitter"], item["loss"])
        q_style = {
            "ping.quality_excellent": OK,
            "ping.quality_good": MID,
            "ping.quality_fair": WARN,
            "ping.quality_poor": BAD,
        }[q_key]
        table.add_row(
            item["host"],
            f"[{color}]{item['avg']:.0f} ms[/]",
            f"{item['min']} ms",
            f"{item['max']} ms",
            f"{item['jitter']:.0f} ms",
            f"{item['loss']}%",
            f"[{q_style}]{t(q_key)}[/]",
        )
    if not results:
        console.print(f"[{WARN}]{t('ping.unreachable')}[/]")
    else:
        console.print(table)
    return results


def _reg_read(root, path: str, name: str):
    try:
        with winreg.OpenKey(root, path) as key:
            value, kind = winreg.QueryValueEx(key, name)
            return value, kind, True
    except OSError:
        return None, None, False


def _reg_write(root, path: str, name: str, value, kind) -> None:
    with winreg.CreateKeyEx(root, path, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, name, 0, kind, value)


def _reg_delete(root, path: str, name: str) -> None:
    try:
        with winreg.OpenKey(root, path, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, name)
    except OSError:
        pass


def _latency_targets() -> list[tuple[str, str, str, object]]:
    targets: list[tuple[str, str, str, object]] = [
        (r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile",
         "NetworkThrottlingIndex", "dword", 0xFFFFFFFF),
        (r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile",
         "SystemResponsiveness", "dword", 10),
    ]
    interfaces = r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces"
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, interfaces) as key:
            index = 0
            while True:
                try:
                    sub = winreg.EnumKey(key, index)
                except OSError:
                    break
                index += 1
                targets.append((f"{interfaces}\\{sub}", "TcpAckFrequency", "dword", 1))
                targets.append((f"{interfaces}\\{sub}", "TCPNoDelay", "dword", 1))
    except OSError:
        pass
    return targets


PING_STEPS = list(range(1, 15))


def apply_latency_profile() -> None:
    warn_line(t("ping.warn"))
    if DRY:
        warn_line(t("ping.dry"))
        return
    ok, failures = apply_tweaks(PING_STEPS)
    run_capture(["ipconfig", "/flushdns"], timeout=30)
    console.print(Text(f"{t('ping.applied')} ({t('pcopt.applied')}: {ok})", style="bold bright_white"))
    if failures:
        console.print(Text(f"{t('pcopt.failed')}: {len(failures)}", style=BAD))
        for line in failures[:6]:
            console.print(Text(f"  {line}", style=DIM))
    log_action(t("log.ping_on"))


def restore_latency_profile() -> None:
    ping_ids = {tw["id"] for tw in TWEAKS if tw["n"] in PING_STEPS}
    if not (ping_ids & applied_ids()):
        console.print(Text(t("ping.no_backup"), style=WARN))
        return
    if DRY:
        warn_line(t("ping.dry"))
        return
    ok, failures = revert_tweaks(PING_STEPS)
    if ok == 0 and not failures:
        console.print(Text(t("ping.no_backup"), style=WARN))
        return
    run_capture(["ipconfig", "/flushdns"], timeout=30)
    console.print(Text(f"{t('ping.restored')} ({ok})", style="bold bright_white"))
    log_action(t("log.ping_off"))


def _avg(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _show_ping_delta(baseline: list[dict], after: list[dict]) -> None:
    before_avg = _avg([x["avg"] for x in baseline])
    after_avg = _avg([x["avg"] for x in after])
    before_jit = _avg([x["jitter"] for x in baseline])
    after_jit = _avg([x["jitter"] for x in after])
    before_loss = _avg([x["loss"] for x in baseline])
    after_loss = _avg([x["loss"] for x in after])

    def line(label: str, old: float, new: float, unit: str) -> None:
        delta = new - old
        if old > 0:
            pct = delta / old * 100
            percent = f"  ({pct:+.0f}%)"
        else:
            percent = ""
        style = "bold bright_white" if delta < 0 else (MID if delta == 0 else WARN)
        console.print(Text(f"{label}: {old:.0f}{unit} -> {new:.0f}{unit}{percent}", style=style))

    console.print()
    console.print(Text(t("ping.delta_title"), style="bold bright_white"))
    line(t("ping.col_avg"), before_avg, after_avg, " ms")
    line(t("ping.col_jitter"), before_jit, after_jit, " ms")
    line(t("ping.col_loss"), before_loss, after_loss, " %")
    better = before_avg > after_avg or before_jit > after_jit
    verdict = t("ping.better") if better else t("ping.same")
    console.print(Text(f"{t('ping.grade')}: {verdict}", style=MID))


def ping_menu() -> None:
    section(t("ping.title"))
    hosts = ["1.1.1.1", "8.8.8.8", "9.9.9.9"]
    baseline = ping_table(hosts, t("ping.baseline"))

    grid = Table.grid(padding=(0, 2))
    grid.add_column(justify="right", width=3)
    grid.add_column()
    grid.add_row(f"[{ACCENT}]1[/]", f"[{MID}]{t('ping.apply')}[/]")
    grid.add_row(f"[{ACCENT}]2[/]", f"[{MID}]{t('ping.restore')}[/]")
    grid.add_row(f"[{ACCENT}]0[/]", f"[{MID}]{t('common.back')}[/]")
    console.print()
    console.print(grid)

    choice = Prompt.ask(
        f"[{ACCENT2}]{t('menu.choice')}[/]",
        choices=["1", "2", "0"],
        show_choices=False,
        console=console,
    )
    if choice == "0":
        return
    if not require_admin():
        pause()
        return
    if not run_confirm("common.confirm"):
        return

    if choice == "1":
        apply_latency_profile()
        if not DRY:
            console.print()
            after = ping_table(hosts, t("ping.after"))
            if baseline and after:
                _show_ping_delta(baseline, after)
    else:
        restore_latency_profile()
    pause()


# --------------------------------------------------------------------------- #
#  PC optimization: 56 stages
# --------------------------------------------------------------------------- #

OPT_BACKUP = BASE_DIR / "optimizer_backup.json"

SP = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile"
TCP = r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters"
TCP_IF = TCP + r"\Interfaces"
PSCHED = r"SOFTWARE\Policies\Microsoft\Windows\Psched"
CDM = r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager"
EXPL = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced"
SEARCHSET = r"SOFTWARE\Microsoft\Windows\CurrentVersion\SearchSettings"
MOUSE = r"Control Panel\Mouse"
KEYBOARD = r"Control Panel\Keyboard"
DESKTOP = r"Control Panel\Desktop"

USB_SUB = "2a737441-1930-4402-8d77-b2bebba308a3"
USB_SET = "48e6b7a6-50f5-4782-a5d4-53bb8f07e226"
PCIE_SUB = "501a4d13-42af-4429-9fd1-a8218c268e20"
PCIE_SET = "ee12f906-d277-404b-b6da-e5fa1a576df5"
CPU_SUB = "54533251-82be-4824-96c1-47b60b740d00"
CORES_SET = "0cc5b647-c1df-4637-891a-dec35c318583"
MINSTATE_SET = "893dee8e-2bef-41e0-89c6-b55d0929964c"
DISK_SUB = "0012ee47-9041-4b5d-9b77-535fba8b1442"
DISKSLEEP_SET = "6738e2c4-e8a5-4a42-b16a-e040e769756e"
HIGH_PERF = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"


def _p(section: str, setting: str, value: int) -> list[list[str]]:
    return [
        ["powercfg", "/setacvalueindex", "SCHEME_CURRENT", section, setting, str(value)],
        ["powercfg", "/setactive", "SCHEME_CURRENT"],
    ]


TWEAKS: list[dict] = [
    # --- Network / latency (1-14) -----------------------------------------
    dict(n=1, id="nagle", g="net", eff="high", risk="low", kind="iface",
         en="Disable Nagle's algorithm", ru="Отключить алгоритм Нейгла",
         den="TcpAckFrequency=1 on every interface: small packets leave immediately.",
         dru="TcpAckFrequency=1 на всех интерфейсах: мелкие пакеты уходят сразу.",
         entries=[("TcpAckFrequency", 1, "dword")]),
    dict(n=2, id="nodelay", g="net", eff="high", risk="low", kind="iface",
         en="Disable delayed ACK", ru="Отключить задержанный ACK",
         den="TCPNoDelay=1 reduces acknowledgment delay.",
         dru="TCPNoDelay=1 уменьшает задержку подтверждений.",
         entries=[("TCPNoDelay", 1, "dword")]),
    dict(n=3, id="throttling", g="net", eff="high", risk="low", kind="reg",
         en="Disable network throttling", ru="Отключить сетевое троттлинг",
         den="NetworkThrottlingIndex removes the 10-packet-per-ms limit.",
         dru="NetworkThrottlingIndex убирает лимит 10 пакетов за мс.",
         entries=[("HKLM", SP, "NetworkThrottlingIndex", 0xFFFFFFFF, "dword")]),
    dict(n=4, id="responsiveness", g="net", eff="medium", risk="low", kind="reg",
         en="Lower multimedia system responsiveness", ru="Снизить системную отзывчивость",
         den="SystemResponsiveness=10 gives games more CPU time.",
         dru="SystemResponsiveness=10 даёт играм больше времени CPU.",
         entries=[("HKLM", SP, "SystemResponsiveness", 10, "dword")]),
    dict(n=5, id="qos", g="net", eff="medium", risk="low", kind="reg",
         en="Reserve 0% bandwidth for QoS", ru="Зарезервировать 0% канала под QoS",
         den="Windows stops reserving 20% of the link.",
         dru="Windows перестаёт резервировать 20% канала.",
         entries=[("HKLM", PSCHED, "NonBestEffortLimit", 0, "dword")]),
    dict(n=6, id="timestamps", g="net", eff="low", risk="low", kind="netsh",
         en="Disable TCP timestamps", ru="Отключить TCP timestamps",
         den="Less per-packet overhead on old routers.",
         dru="Меньше накладных расходов на старых роутерах.",
         cmd=["netsh", "int", "tcp", "set", "global", "timestamps=disabled"],
         revert=["netsh", "int", "tcp", "set", "global", "timestamps=default"]),
    dict(n=7, id="ecn", g="net", eff="low", risk="low", kind="netsh",
         en="Disable ECN", ru="Отключить ECN",
         den="Helps with routers that mishandle ECN.",
         dru="Помогает с роутерами, которые ломают ECN.",
         cmd=["netsh", "int", "tcp", "set", "global", "ecncapability=disabled"],
         revert=["netsh", "int", "tcp", "set", "global", "ecncapability=default"]),
    dict(n=8, id="autotuning", g="net", eff="medium", risk="low", kind="netsh",
         en="Reset TCP auto-tuning to normal", ru="Сбросить автотюнинг TCP в normal",
         den="Reverts aggressive or disabled auto-tuning.",
         dru="Возвращает автотюнинг к нормальному режиму.",
         cmd=["netsh", "int", "tcp", "set", "global", "autotuninglevel=normal"],
         revert=["netsh", "int", "tcp", "set", "global", "autotuninglevel=normal"]),
    dict(n=9, id="rss", g="net", eff="medium", risk="low", kind="netsh",
         en="Enable RSS", ru="Включить RSS",
         den="Receive Side Scaling spreads packets across CPU cores.",
         dru="RSS распределяет обработку пакетов по ядрам.",
         cmd=["netsh", "int", "tcp", "set", "global", "rss=enabled"],
         revert=["netsh", "int", "tcp", "set", "global", "rss=enabled"]),
    dict(n=10, id="chimney", g="net", eff="low", risk="low", kind="netsh",
         en="Disable TCP chimney offload", ru="Отключить TCP chimney offload",
         den="Fixes stutter on some network cards.",
         dru="Убирает рывки на части сетевых карт.",
         cmd=["netsh", "int", "tcp", "set", "global", "chimney=disabled"],
         revert=["netsh", "int", "tcp", "set", "global", "chimney=default"]),
    dict(n=11, id="netdma", g="net", eff="low", risk="low", kind="netsh",
         en="Disable NetDMA", ru="Отключить NetDMA",
         den="Legacy DMA offload can add latency.",
         dru="Старый DMA-offload может добавлять задержку.",
         cmd=["netsh", "int", "tcp", "set", "global", "netdma=disabled"],
         revert=["netsh", "int", "tcp", "set", "global", "netdma=default"]),
    dict(n=12, id="retrans", g="net", eff="low", risk="low", kind="reg",
         en="Reduce TCP retransmissions", ru="Уменьшить число повторов TCP",
         den="TcpMaxDataRetransmissions=5 detects dropped links faster.",
         dru="TcpMaxDataRetransmissions=5 быстрее замечает обрывы.",
         entries=[("HKLM", TCP, "TcpMaxDataRetransmissions", 5, "dword")]),
    dict(n=13, id="flushdns", g="net", eff="low", risk="low", kind="action",
         en="Flush DNS cache", ru="Сбросить кэш DNS",
         den="Removes stale DNS records.",
         dru="Удаляет устаревшие DNS-записи.",
         cmd=["ipconfig", "/flushdns"]),
    dict(n=14, id="arpcache", g="net", eff="low", risk="low", kind="action",
         en="Clear ARP cache", ru="Очистить ARP-кэш",
         den="Refreshes local address mappings.",
         dru="Обновляет локальные привязки адресов.",
         cmd=["netsh", "interface", "ip", "delete", "arpcache"]),

    # --- Power / CPU (15-26) ----------------------------------------------
    dict(n=15, id="highperf", g="power", eff="high", risk="low", kind="scheme",
         en="High performance power plan", ru="Схема питания «Высокая производительность»",
         den="Stops the CPU from parking and downclocking aggressively.",
         dru="Не даёт CPU парковаться и сильно снижать частоту.",
         guid=HIGH_PERF),
    dict(n=16, id="usb_suspend", g="power", eff="low", risk="low", kind="power",
         en="Disable USB selective suspend", ru="Отключить выборочное отключение USB",
         den="Prevents USB mice/keyboards from sleeping.",
         dru="Не даёт USB-мыши и клавиатуре засыпать.",
         cmds=_p(USB_SUB, USB_SET, 0), revert=_p(USB_SUB, USB_SET, 1)),
    dict(n=17, id="pcie_aspm", g="power", eff="medium", risk="low", kind="power",
         en="Disable PCIe link power saving", ru="Отключить энергосбережение PCIe",
         den="Can remove GPU micro-stutter.",
         dru="Может убрать микрорывки GPU.",
         cmds=_p(PCIE_SUB, PCIE_SET, 0), revert=_p(PCIE_SUB, PCIE_SET, 0)),
    dict(n=18, id="core_parking", g="power", eff="high", risk="medium", kind="power",
         en="Disable CPU core parking", ru="Отключить парковку ядер CPU",
         den="All cores stay available for the game.",
         dru="Все ядра остаются доступными игре.",
         cmds=_p(CPU_SUB, CORES_SET, 100), revert=_p(CPU_SUB, CORES_SET, 100)),
    dict(n=19, id="cpu_min", g="power", eff="medium", risk="high", kind="power",
         en="Keep CPU at 100% minimum state", ru="Держать CPU на 100% минимума",
         den="Maximum responsiveness, higher heat and power draw.",
         dru="Максимальная отзывчивость, больше нагрева и потребления.",
         cmds=_p(CPU_SUB, MINSTATE_SET, 100), revert=_p(CPU_SUB, MINSTATE_SET, 5)),
    dict(n=20, id="disk_sleep", g="power", eff="low", risk="low", kind="power",
         en="Never sleep hard drives", ru="Не отключать жёсткие диски",
         den="Removes wake-up lag during gameplay.",
         dru="Убирает задержку пробуждения в игре.",
         cmds=_p(DISK_SUB, DISKSLEEP_SET, 0), revert=_p(DISK_SUB, DISKSLEEP_SET, 20)),
    dict(n=21, id="hibernate", g="power", eff="medium", risk="low", kind="action",
         en="Disable hibernation", ru="Отключить гибернацию",
         den="Frees disk space and disables fast startup.",
         dru="Освобождает диск и отключает быстрый запуск.",
         cmd=["powercfg", "/h", "off"], revert=["powercfg", "/h", "on"]),
    dict(n=22, id="fast_startup", g="power", eff="low", risk="low", kind="reg",
         en="Disable Fast Startup", ru="Отключить быстрый запуск",
         den="A real reboot instead of a hybrid sleep.",
         dru="Настоящая перезагрузка вместо гибридного сна.",
         entries=[("HKLM", r"SYSTEM\CurrentControlSet\Control\Session Manager\Power",
                   "HiberbootEnabled", 0, "dword")]),
    dict(n=23, id="game_mode", g="power", eff="medium", risk="low", kind="reg",
         en="Enable Windows Game Mode", ru="Включить игровой режим Windows",
         den="Prioritises the foreground game.",
         dru="Даёт приоритет игре в активном окне.",
         entries=[("HKCU", r"SOFTWARE\Microsoft\GameBar", "AllowAutoGameMode", 1, "dword"),
                  ("HKCU", r"SOFTWARE\Microsoft\GameBar", "AutoGameModeEnabled", 1, "dword")]),
    dict(n=24, id="game_dvr", g="power", eff="medium", risk="low", kind="reg",
         en="Disable Game DVR background recording", ru="Отключить фоновую запись Game DVR",
         den="Removes the always-on capture overhead.",
         dru="Убирает постоянные накладные расходы на запись.",
         entries=[("HKCU", r"System\GameConfigStore", "GameDVR_Enabled", 0, "dword"),
                  ("HKCU", r"SOFTWARE\Microsoft\Windows\CurrentVersion\GameDVR",
                   "AppCaptureEnabled", 0, "dword")]),
    dict(n=25, id="win32prio", g="power", eff="medium", risk="low", kind="reg",
         en="Favour foreground apps", ru="Приоритет активным приложениям",
         den="Win32PrioritySeparation=26 gives more CPU to the active window.",
         dru="Win32PrioritySeparation=26 даёт больше CPU активному окну.",
         entries=[("HKLM", r"SYSTEM\CurrentControlSet\Control\PriorityControl",
                   "Win32PrioritySeparation", 26, "dword")]),
    dict(n=26, id="power_throttling", g="power", eff="medium", risk="low", kind="reg",
         en="Disable Power Throttling", ru="Отключить Power Throttling",
         den="Stops Windows from throttling background game threads.",
         dru="Windows перестаёт тормозить фоновые потоки игры.",
         entries=[("HKLM", r"SYSTEM\CurrentControlSet\Control\Power\PowerThrottling",
                   "PowerThrottlingOff", 1, "dword")]),

    # --- Services (27-36) -------------------------------------------------
    dict(n=27, id="sysmain", g="services", eff="low", risk="medium", kind="service",
         en="Disable SysMain (Superfetch)", ru="Отключить SysMain (Superfetch)",
         den="Less background disk activity on SSDs.",
         dru="Меньше фоновой активности диска на SSD.",
         service="SysMain"),
    dict(n=28, id="wsearch", g="services", eff="low", risk="medium", kind="service",
         en="Disable Windows Search indexing", ru="Отключить индексацию Windows Search",
         den="Lower disk load, but search becomes slower.",
         dru="Меньше нагрузка на диск, но поиск медленнее.",
         service="WSearch"),
    dict(n=29, id="spooler", g="services", eff="low", risk="medium", kind="service",
         en="Disable Print Spooler", ru="Отключить диспетчер печати",
         den="No printers will work while disabled.",
         dru="Печать не будет работать, пока служба отключена.",
         service="Spooler"),
    dict(n=30, id="fax", g="services", eff="low", risk="low", kind="service",
         en="Disable Fax service", ru="Отключить службу факса",
         den="You almost certainly do not need it.",
         dru="Она почти наверняка не нужна.",
         service="Fax"),
    dict(n=31, id="xbox_gip", g="services", eff="low", risk="low", kind="service",
         en="Disable Xbox controller service", ru="Отключить службу Xbox-контроллера",
         den="Only if you do not use an Xbox gamepad.",
         dru="Только если не используете Xbox-геймпад.",
         service="XboxGipSvc"),
    dict(n=32, id="xbox_auth", g="services", eff="low", risk="low", kind="service",
         en="Disable Xbox auth manager", ru="Отключить Xbox auth manager",
         den="Not needed without Xbox Live games.",
         dru="Не нужна без игр Xbox Live.",
         service="XblAuthManager"),
    dict(n=33, id="xbox_save", g="services", eff="low", risk="low", kind="service",
         en="Disable Xbox save manager", ru="Отключить Xbox save manager",
         den="Not needed without Xbox cloud saves.",
         dru="Не нужна без облачных сохранений Xbox.",
         service="XblGameSave"),
    dict(n=34, id="xbox_net", g="services", eff="low", risk="low", kind="service",
         en="Disable Xbox networking service", ru="Отключить сетевую службу Xbox",
         den="Not needed without Xbox Live games.",
         dru="Не нужна без игр Xbox Live.",
         service="XboxNetApiSvc"),
    dict(n=35, id="remote_registry", g="services", eff="medium", risk="low", kind="service",
         en="Disable Remote Registry", ru="Отключить удалённый реестр",
         den="Closes a remote attack surface.",
         dru="Закрывает удалённую поверхность атаки.",
         service="RemoteRegistry"),
    dict(n=36, id="diagtrack", g="services", eff="medium", risk="low", kind="service",
         en="Disable telemetry service", ru="Отключить службу телеметрии",
         den="Stops DiagTrack diagnostics.",
         dru="Останавливает диагностику DiagTrack.",
         service="DiagTrack"),

    # --- System (37-46) ---------------------------------------------------
    dict(n=37, id="wer", g="system", eff="low", risk="low", kind="service",
         en="Disable Error Reporting service", ru="Отключить службу отчётов об ошибках",
         den="No crash reports are sent.",
         dru="Отчёты о падениях не отправляются.",
         service="WerSvc"),
    dict(n=38, id="dosvc", g="system", eff="low", risk="low", kind="service",
         en="Disable Delivery Optimization service", ru="Отключить службу оптимизации доставки",
         den="Stops background update sharing.",
         dru="Прекращает фоновый обмен обновлениями.",
         service="DoSvc"),
    dict(n=39, id="telemetry", g="system", eff="medium", risk="low", kind="reg",
         en="Set telemetry to minimum", ru="Телеметрия на минимум",
         den="AllowTelemetry=0 policy.",
         dru="Политика AllowTelemetry=0.",
         entries=[("HKLM", r"SOFTWARE\Policies\Microsoft\Windows\DataCollection",
                   "AllowTelemetry", 0, "dword")]),
    dict(n=40, id="tips", g="system", eff="low", risk="low", kind="reg",
         en="Disable Windows tips and suggestions", ru="Отключить советы Windows",
         den="No promoted content in the OS.",
         dru="Никакого рекламного контента в системе.",
         entries=[("HKCU", CDM, "SubscribedContent-338389Enabled", 0, "dword"),
                  ("HKCU", CDM, "SystemPaneSuggestionsEnabled", 0, "dword"),
                  ("HKCU", CDM, "SoftLandingEnabled", 0, "dword")]),
    dict(n=41, id="bg_apps", g="system", eff="medium", risk="medium", kind="reg",
         en="Block background apps", ru="Запретить фоновые приложения",
         den="Apps stop running when closed.",
         dru="Приложения перестают работать после закрытия.",
         entries=[("HKLM", r"SOFTWARE\Policies\Microsoft\Windows\AppPrivacy",
                   "LetAppsRunInBackground", 2, "dword")]),
    dict(n=42, id="search_highlights", g="system", eff="low", risk="low", kind="reg",
         en="Disable search highlights", ru="Отключить подсказки в поиске",
         den="No dynamic content in the search box.",
         dru="Никакого динамического контента в поиске.",
         entries=[("HKCU", SEARCHSET, "IsDynamicSearchBoxEnabled", 0, "dword")]),
    dict(n=43, id="widgets", g="system", eff="low", risk="low", kind="reg",
         en="Disable Widgets button", ru="Убрать кнопку виджетов",
         den="Hides the widget feed on the taskbar.",
         dru="Скрывает ленту виджетов на панели задач.",
         entries=[("HKCU", EXPL, "TaskbarDa", 0, "dword")]),
    dict(n=44, id="chat", g="system", eff="low", risk="low", kind="reg",
         en="Disable Chat button", ru="Убрать кнопку чата",
         den="Hides the Teams/Chat icon.",
         dru="Скрывает иконку Teams/чата.",
         entries=[("HKCU", EXPL, "TaskbarMn", 0, "dword")]),
    dict(n=45, id="copilot", g="system", eff="low", risk="low", kind="reg",
         en="Disable Copilot", ru="Отключить Copilot",
         den="Turns off the Copilot integration.",
         dru="Отключает интеграцию Copilot.",
         entries=[("HKCU", r"SOFTWARE\Policies\Microsoft\Windows\WindowsCopilot",
                   "TurnOffWindowsCopilot", 1, "dword")]),
    dict(n=46, id="visual_fx", g="system", eff="medium", risk="low", kind="reg",
         en="Set visual effects to best performance", ru="Визуальные эффекты на «быстродействие»",
         den="Disables shadows and animations system-wide.",
         dru="Отключает тени и анимации во всей системе.",
         entries=[("HKCU", r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects",
                   "VisualFXSetting", 2, "dword")]),

    # --- Interface (47-56) ------------------------------------------------
    dict(n=47, id="min_animate", g="ui", eff="low", risk="low", kind="reg",
         en="Disable window animations", ru="Отключить анимации окон",
         den="MinAnimate=0.",
         dru="MinAnimate=0.",
         entries=[("HKCU", r"Control Panel\Desktop\WindowMetrics", "MinAnimate", "0", "sz")]),
    dict(n=48, id="taskbar_anim", g="ui", eff="low", risk="low", kind="reg",
         en="Disable taskbar animations", ru="Отключить анимации панели задач",
         den="TaskbarAnimations=0.",
         dru="TaskbarAnimations=0.",
         entries=[("HKCU", EXPL, "TaskbarAnimations", 0, "dword")]),
    dict(n=49, id="aero_peek", g="ui", eff="low", risk="low", kind="reg",
         en="Disable Aero Peek", ru="Отключить Aero Peek",
         den="No desktop preview on hover.",
         dru="Нет предпросмотра рабочего стола при наведении.",
         entries=[("HKCU", r"SOFTWARE\Microsoft\Windows\DWM", "EnableAeroPeek", 0, "dword")]),
    dict(n=50, id="thumbnails", g="ui", eff="low", risk="low", kind="reg",
         en="Disable thumbnails in Explorer", ru="Отключить эскизы в Проводнике",
         den="Icons only: faster folders with many files.",
         dru="Только значки: папки с кучей файлов открываются быстрее.",
         entries=[("HKCU", EXPL, "IconsOnly", 1, "dword")]),
    dict(n=51, id="mouse_accel", g="ui", eff="medium", risk="low", kind="reg",
         en="Disable mouse acceleration", ru="Отключить ускорение мыши",
         den="Raw input feel, important for shooters.",
         dru="Ощущение сырого ввода, важно для шутеров.",
         entries=[("HKCU", MOUSE, "MouseSpeed", "0", "sz"),
                  ("HKCU", MOUSE, "MouseThreshold1", "0", "sz"),
                  ("HKCU", MOUSE, "MouseThreshold2", "0", "sz")]),
    dict(n=52, id="keyboard_repeat", g="ui", eff="low", risk="low", kind="reg",
         en="Fast keyboard repeat", ru="Быстрое повторение клавиш",
         den="KeyboardDelay=0.",
         dru="KeyboardDelay=0.",
         entries=[("HKCU", KEYBOARD, "KeyboardDelay", "0", "sz")]),
    dict(n=53, id="menu_delay", g="ui", eff="low", risk="low", kind="reg",
         en="Remove menu delay", ru="Убрать задержку меню",
         den="MenuShowDelay=0.",
         dru="MenuShowDelay=0.",
         entries=[("HKCU", DESKTOP, "MenuShowDelay", "0", "sz")]),
    dict(n=54, id="drag_full", g="ui", eff="low", risk="low", kind="reg",
         en="Show only window outline while dragging", ru="Показывать только контур при перетаскивании",
         den="DragFullWindows=0.",
         dru="DragFullWindows=0.",
         entries=[("HKCU", DESKTOP, "DragFullWindows", "0", "sz")]),
    dict(n=55, id="search_web", g="ui", eff="low", risk="low", kind="reg",
         en="Disable web results in Start search", ru="Отключить веб-результаты в поиске",
         den="Local results only.",
         dru="Только локальные результаты.",
         entries=[("HKCU", SEARCHSET, "BingSearchEnabled", 0, "dword"),
                  ("HKCU", SEARCHSET, "CortanaConsent", 0, "dword")]),
    dict(n=56, id="game_tips", g="ui", eff="low", risk="low", kind="reg",
         en="Disable Game Bar tips", ru="Отключить подсказки Game Bar",
         den="No suggestion popups while gaming.",
         dru="Никаких всплывающих подсказок в играх.",
         entries=[("HKCU", CDM, "SubscribedContent-338393Enabled", 0, "dword"),
                  ("HKCU", CDM, "SubscribedContent-353694Enabled", 0, "dword"),
                  ("HKCU", CDM, "SubscribedContent-353696Enabled", 0, "dword")]),
]


def loc(pair) -> str:
    return pair[0] if LANG == "en" else pair[1]


def _load_opt() -> dict:
    try:
        data = json.loads(OPT_BACKUP.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("applied"), dict):
            return data
    except Exception:
        pass
    return {"applied": {}}


def _save_opt(data: dict) -> None:
    try:
        BASE_DIR.mkdir(parents=True, exist_ok=True)
        OPT_BACKUP.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except OSError:
        pass


def applied_ids() -> set[str]:
    return set(_load_opt().get("applied", {}).keys())


def _hive(root: str):
    return winreg.HKEY_LOCAL_MACHINE if root == "HKLM" else winreg.HKEY_CURRENT_USER


def _reg_get(root: str, path: str, name: str):
    try:
        with winreg.OpenKey(_hive(root), path) as key:
            value, kind = winreg.QueryValueEx(key, name)
            return True, value, kind
    except OSError:
        return False, None, None


def _reg_set(root: str, path: str, name: str, value, vtype: str) -> None:
    kind = winreg.REG_DWORD if vtype == "dword" else winreg.REG_SZ
    with winreg.CreateKeyEx(_hive(root), path, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, name, 0, kind, value)


def _reg_del(root: str, path: str, name: str) -> None:
    try:
        with winreg.OpenKey(_hive(root), path, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, name)
    except OSError:
        pass


def _interface_paths() -> list[str]:
    paths = []
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, TCP_IF) as key:
            index = 0
            while True:
                try:
                    sub = winreg.EnumKey(key, index)
                except OSError:
                    break
                index += 1
                paths.append(f"{TCP_IF}\\{sub}")
    except OSError:
        pass
    return paths


def _service_start(name: str) -> int | None:
    path = rf"SYSTEM\CurrentControlSet\Services\{name}"
    ok, value, _ = _reg_get("HKLM", path, "Start")
    return int(value) if ok else None


def _set_service_start(name: str, value: int) -> None:
    path = rf"SYSTEM\CurrentControlSet\Services\{name}"
    _reg_set("HKLM", path, "Start", value, "dword")


def _reg_entries(tw: dict) -> list[tuple[str, str, str, object, str]]:
    if tw["kind"] == "iface":
        out = []
        for path in _interface_paths():
            for name, value, vtype in tw["entries"]:
                out.append(("HKLM", path, name, value, vtype))
        return out
    return list(tw.get("entries", []))


def _active_scheme() -> str | None:
    _, out = run_capture(["powercfg", "/getactivescheme"], timeout=20)
    match = re.search(r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})", out)
    return match.group(1) if match else None


def _apply_one(tw: dict) -> dict:
    kind = tw["kind"]
    errors: list[str] = []
    if kind in ("reg", "iface"):
        items = []
        for root, path, name, value, vtype in _reg_entries(tw):
            existed, old, old_kind = _reg_get(root, path, name)
            items.append(dict(root=root, path=path, name=name, existed=existed,
                              value=old, vtype=vtype))
            try:
                _reg_set(root, path, name, value, vtype)
                ok, actual, _ = _reg_get(root, path, name)
                if not ok or actual != value:
                    errors.append(f"{name}: value did not stick")
            except OSError as exc:
                errors.append(f"{name}: {exc}")
        return {"kind": kind, "items": items, "_errors": errors}
    if kind == "service":
        name = tw["service"]
        old = _service_start(name)
        if old is None:
            raise OSError(f"service not found: {name}")
        _set_service_start(name, 4)
        if _service_start(name) != 4:
            errors.append(f"{name}: start mode did not change")
        return {"kind": "service", "name": name, "start": old, "_errors": errors}
    if kind == "scheme":
        previous = _active_scheme()
        code, out = run_capture(["powercfg", "/setactive", tw["guid"]], timeout=30)
        if code != 0:
            errors.append(f"power scheme: {out.strip()[:160]}")
        return {"kind": "scheme", "previous": previous, "_errors": errors}
    if kind == "power":
        for cmd in tw["cmds"]:
            code, out = run_capture(cmd, timeout=30)
            if code != 0:
                errors.append(f"{' '.join(cmd[:4])}: {out.strip()[:120]}")
        return {"kind": "power", "revert": tw.get("revert", []), "_errors": errors}
    if kind in ("netsh", "action"):
        code, out = run_capture(tw["cmd"], timeout=60)
        if code != 0 and kind == "netsh":
            errors.append(f"{' '.join(tw['cmd'][:5])}: {out.strip()[:120]}")
        return {"kind": kind, "revert": tw.get("revert"), "_errors": errors}
    raise ValueError(kind)


def _revert_one(tw: dict, backup: dict) -> None:
    kind = backup.get("kind", tw["kind"])
    if kind in ("reg", "iface"):
        for item in backup.get("items", []):
            if item.get("existed"):
                _reg_set(item["root"], item["path"], item["name"],
                         item["value"], item["vtype"])
            else:
                _reg_del(item["root"], item["path"], item["name"])
    elif kind == "service":
        _set_service_start(backup["name"], int(backup["start"]))
    elif kind == "scheme":
        if backup.get("previous"):
            run_capture(["powercfg", "/setactive", backup["previous"]], timeout=30)
    elif kind in ("power", "netsh", "action"):
        for cmd in backup.get("revert") or []:
            run_capture(cmd, timeout=60)


def apply_tweaks(nums, announce: bool = True) -> tuple[int, list[str]]:
    data = _load_opt()
    applied = data.setdefault("applied", {})
    by_num = {tw["n"]: tw for tw in TWEAKS}
    ok, failures = 0, []
    for num in sorted(set(nums)):
        tw = by_num.get(num)
        if not tw or tw["id"] in applied:
            continue
        try:
            backup = _apply_one(tw)
            for error in backup.pop("_errors", []):
                failures.append(f"#{num} {loc((tw['en'], tw['ru']))}: {error}")
            applied[tw["id"]] = backup
            ok += 1
        except Exception as exc:
            failures.append(f"#{num} {loc((tw['en'], tw['ru']))}: {exc}")
    _save_opt(data)
    return ok, failures


def revert_tweaks(nums) -> tuple[int, list[str]]:
    data = _load_opt()
    applied = data.setdefault("applied", {})
    by_num = {tw["n"]: tw for tw in TWEAKS}
    ok, failures = 0, []
    for num in sorted(set(nums)):
        tw = by_num.get(num)
        if not tw or tw["id"] not in applied:
            continue
        try:
            _revert_one(tw, applied[tw["id"]])
            applied.pop(tw["id"], None)
            ok += 1
        except Exception as exc:
            failures.append(f"#{num} {loc((tw['en'], tw['ru']))}: {exc}")
    _save_opt(data)
    return ok, failures


def _group_label(group: str) -> str:
    return t(f"pcopt.grp_{group}")


def _effect_label(effect: str) -> str:
    return t(f"pcopt.effect_{effect}")


def _risk_style(risk: str) -> str:
    return {"low": MID, "medium": WARN, "high": BAD}.get(risk, MID)


def show_tweaks(only_applied: bool = False) -> None:
    applied = applied_ids()
    table = Table(box=box.SIMPLE_HEAD, expand=True, border_style=BORDER)
    table.add_column(t("pcopt.stage"), justify="right", width=3)
    table.add_column(t("pcopt.group"), style=DIM)
    table.add_column(t("pcopt.name"), style="white")
    table.add_column(t("pcopt.effect"), justify="center")
    table.add_column(t("pcopt.risk"), justify="center")
    table.add_column(t("pcopt.status"), justify="center")
    for tw in TWEAKS:
        if only_applied and tw["id"] not in applied:
            continue
        state = f"[{OK}]{t('pcopt.on')}[/]" if tw["id"] in applied else f"[{DIM}]{t('pcopt.off')}[/]"
        table.add_row(
            str(tw["n"]),
            _group_label(tw["g"]),
            loc((tw["en"], tw["ru"])),
            _effect_label(tw["eff"]),
            f"[{_risk_style(tw['risk'])}]{tw['risk']}[/]",
            state,
        )
    console.print(table)


def pc_optimization_menu() -> None:
    while True:
        section(t("pcopt.title"))
        if not is_admin():
            warn_line(t("pcopt.admin_hint"))
        grid = Table.grid(padding=(0, 2))
        grid.add_column(justify="right", width=3)
        grid.add_column()
        entries = [
            ("1", "pcopt.show"),
            ("2", "pcopt.apply"),
            ("3", "pcopt.safe"),
            ("4", "pcopt.aggressive"),
            ("5", "pcopt.revert"),
            ("6", "pcopt.revert_all"),
            ("0", "common.back"),
        ]
        for number, key in entries:
            grid.add_row(f"[{ACCENT}]{number}[/]", f"[{MID}]{t(key)}[/]")
        console.print(grid)
        choice = Prompt.ask(
            f"[{ACCENT2}]{t('menu.choice')}[/]",
            choices=[e[0] for e in entries],
            show_choices=False,
            console=console,
        )
        if choice == "0":
            return

        if choice == "1":
            show_tweaks()
            pause()
            continue

        if choice == "2":
            raw = Prompt.ask(f"[{ACCENT2}]{t('pcopt.select')}[/]", default="", console=console)
            token = raw.strip().lower()
            if token in ("safe", "безопасный", "безопасно"):
                nums = {tw["n"] for tw in TWEAKS if tw["risk"] == "low"}
            elif token in ("aggressive", "агрессивный", "max", "все"):
                nums = {tw["n"] for tw in TWEAKS}
            else:
                nums = parse_selection(raw, [tw["n"] for tw in TWEAKS])
            if not nums:
                console.print(Text(t("pcopt.none"), style=WARN))
                pause()
                continue
            if not run_confirm("pcopt.confirm", n=len(nums)):
                continue
        elif choice == "3":
            nums = {tw["n"] for tw in TWEAKS if tw["risk"] == "low"}
            if not run_confirm("pcopt.confirm", n=len(nums)):
                continue
        elif choice == "4":
            nums = {tw["n"] for tw in TWEAKS}
            warn_line(t("pcopt.confirm_all"))
            if not run_confirm("common.confirm"):
                continue
        elif choice == "5":
            raw = Prompt.ask(f"[{ACCENT2}]{t('pcopt.select_revert')}[/]", default="", console=console)
            nums = parse_selection(raw, [tw["n"] for tw in TWEAKS])
            if not nums:
                console.print(Text(t("pcopt.none"), style=WARN))
                pause()
                continue
            if not run_confirm("pcopt.revert_confirm", n=len(nums)):
                continue
            if DRY:
                warn_line(t("common.dry_msg"))
                console.print(Text(f"{t('pcopt.selected')}: {len(nums)}", style=MID))
                pause()
                continue
            ok, failures = revert_tweaks(nums)
            _report_opt(ok, failures, reverted=True)
            pause()
            continue
        elif choice == "6":
            nums = {tw["n"] for tw in TWEAKS if tw["id"] in applied_ids()}
            if not nums:
                console.print(Text(t("pcopt.none_applied"), style=DIM))
                pause()
                continue
            warn_line(t("pcopt.revert_all_confirm"))
            if not run_confirm("common.confirm"):
                continue
            if DRY:
                warn_line(t("common.dry_msg"))
                console.print(Text(f"{t('pcopt.selected')}: {len(nums)}", style=MID))
                pause()
                continue
            ok, failures = revert_tweaks(nums)
            _report_opt(ok, failures, reverted=True)
            pause()
            continue

        if DRY:
            warn_line(t("common.dry_msg"))
            console.print(Text(f"{t('pcopt.selected')}: {len(nums)}", style=MID))
            pause()
            continue
        high = sum(1 for tw in TWEAKS if tw["n"] in nums and tw["risk"] == "high")
        if high:
            warn_line(t("pcopt.high_count", n=high))
        ok, failures = apply_tweaks(nums)
        _report_opt(ok, failures)
        pause()


def _report_opt(ok: int, failures: list[str], reverted: bool = False) -> None:
    console.print()
    console.print(Text(f"{t('pcopt.reverted') if reverted else t('pcopt.applied')}: {ok}",
                       style="bold bright_white"))
    if failures:
        console.print(Text(f"{t('pcopt.failed')}: {len(failures)}", style=BAD))
        for line in failures[:8]:
            console.print(Text(f"  {line}", style=DIM))
    console.print(Text(t("pcopt.reboot"), style=DIM))
    log_action(f"PC optimization: {'revert' if reverted else 'apply'} {ok}, failed {len(failures)}")


PROFILES: list[dict] = [
    dict(id="fortnite_ping", name=("Fortnite — Ping", "Fortnite — Пинг"),
         desc=("Network and latency stages only: minimal risk, maximum response.",
               "Только сеть и задержка: минимальный риск, максимальный отклик."),
         steps=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 23, 24, 25, 26],
         tips=(["Fullscreen, VSync off, cap FPS at monitor refresh.",
                "NVIDIA Reflex: On + Boost, low latency mode: Ultra.",
                "Use Ethernet, not Wi-Fi, for stable ping.",
                "Close browsers and launchers before playing."],
               ["Полный экран, VSync выкл, лимит FPS по герцовке.",
                "NVIDIA Reflex: On + Boost, low latency mode: Ultra.",
                "Используйте кабель вместо Wi-Fi для стабильного пинга.",
                "Закройте браузеры и лаунчеры перед игрой."])),
    dict(id="fortnite_full", name=("Fortnite — Full method", "Fortnite — Фулл метод"),
         desc=("Ping stages plus power, services, system and input tuning.",
               "Сетевые ступени плюс питание, службы, система и ввод."),
         steps=list(range(1, 57)),
         tips=(["Reboot after applying — all 56 stages need it.",
                "Fullscreen, VSync off, NVIDIA Reflex: On + Boost.",
                "Disable replays, high-quality effects and performance mode.",
                "Update GPU driver from NVIDIA, not Windows Update."],
               ["Перезагрузитесь после применения — нужны все 56 ступеней.",
                "Полный экран, VSync выкл, NVIDIA Reflex: On + Boost.",
                "Отключите повторы, качественные эффекты и performance mode.",
                "Обновляйте драйвер GPU с сайта NVIDIA, не через Windows Update."])),
    dict(id="cs2", name=("CS2", "CS2"),
         desc=("Raw input, low latency, stable frame time.",
               "Сырой ввод, низкая задержка, стабильный фреймтайм."),
         steps=[1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 15, 18, 23, 24, 25,
                26, 27, 31, 32, 33, 34, 39, 41, 46, 47, 48, 49, 50, 51, 54, 55],
         tips=(["Fullscreen, VSync off, fps_max 0 or refresh x2.",
                "NVIDIA Reflex: Enabled + Boost.",
                "Disable Steam overlay and background recording.",
                "Use -high -novid launch options."],
               ["Полный экран, VSync выкл, fps_max 0 или герцовка x2.",
                "NVIDIA Reflex: Enabled + Boost.",
                "Отключите оверлей Steam и фоновую запись.",
                "Параметры запуска -high -novid."])),
    dict(id="valorant", name=("Valorant", "Valorant"),
         desc=("Low latency for a competitive shooter.",
               "Низкая задержка для соревновательного шутера."),
         steps=[1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 15, 18, 23, 24, 25,
                26, 27, 31, 32, 33, 34, 39, 46, 47, 48, 49, 50, 51, 54, 55],
         tips=(["VSync off, NVIDIA Reflex: On.",
                "Fullscreen, cap FPS at refresh rate.",
                "Disable background recording and overlays.",
                "Keep Vanguard enabled — the profile does not touch it."],
               ["VSync выкл, NVIDIA Reflex: On.",
                "Полный экран, лимит FPS по герцовке.",
                "Отключите фоновую запись и оверлеи.",
                "Vanguard не трогаем — профиль его не затрагивает."])),
    dict(id="apex", name=("Apex Legends", "Apex Legends"),
         desc=("Frame-time stability for a battle royale.",
               "Стабильный фреймтайм для королевской битвы."),
         steps=[1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 15, 17, 18, 23, 24,
                25, 26, 27, 31, 32, 33, 34, 39, 41, 46, 47, 48, 49, 50, 51],
         tips=(["Fullscreen, VSync off, adaptive resolution off.",
                "Texture streaming budget: low for stable FPS.",
                "Disable Origin/EA overlay.",
                "Cap FPS slightly below your average."],
               ["Полный экран, VSync выкл, адаптивное разрешение выкл.",
                "Texture streaming budget: low для стабильного FPS.",
                "Отключите оверлей Origin/EA.",
                "Лимит FPS чуть ниже среднего значения."])),
    dict(id="dota", name=("Dota 2", "Dota 2"),
         desc=("Stable CPU-bound performance.",
               "Стабильная производительность, упирающаяся в CPU."),
         steps=[1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 15, 18, 23, 24, 25,
                26, 27, 31, 32, 33, 34, 39, 41, 46, 47, 48, 49, 50],
         tips=(["Exclusive fullscreen, VSync off.",
                "Render quality: low, effects: low.",
                "Disable Steam overlay and background recording.",
                "Use -high launch option."],
               ["Эксклюзивный полный экран, VSync выкл.",
                "Качество рендера: низкое, эффекты: низкие.",
                "Отключите оверлей Steam и фоновую запись.",
                "Параметр запуска -high."])),
    dict(id="minecraft", name=("Minecraft", "Minecraft"),
         desc=("CPU and Java friendly: less background, more frames.",
               "Дружелюбно к CPU и Java: меньше фона, больше FPS."),
         steps=[1, 2, 3, 4, 5, 13, 15, 18, 19, 23, 24, 25, 26, 27, 39,
                41, 46, 47, 48, 49, 50, 51, 54, 55],
         tips=(["Install Sodium/Fabric for a big FPS boost.",
                "Allocate 4–8 GB RAM, no more.",
                "Render distance 8–12, simulation distance 5.",
                "Disable VSync and cap FPS."],
               ["Поставьте Sodium/Fabric — большой прирост FPS.",
                "Выделите 4–8 ГБ ОЗУ, не больше.",
                "Дальность прорисовки 8–12, симуляции 5.",
                "Отключите VSync и ограничьте FPS."])),
    dict(id="universal", name=("Universal max performance", "Универсальный максимум"),
         desc=("Everything safe plus the useful risky stages.",
               "Всё безопасное плюс полезные рискованные ступени."),
         steps=[1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 15, 17, 18, 23, 24,
                25, 26, 27, 29, 31, 32, 33, 34, 35, 39, 40, 41, 46,
                47, 48, 49, 50, 51, 54, 55, 56],
         tips=(["Reboot after applying for everything to take effect.",
                "Update the GPU driver from the vendor, not Windows Update.",
                "Close browsers and launchers during gaming.",
                "Check temperatures: more performance means more heat."],
               ["Перезагрузитесь после применения.",
                "Обновляйте драйвер GPU с сайта вендора, не через Windows Update.",
                "Закрывайте браузеры и лаунчеры во время игры.",
                "Следите за температурой: производительность = нагрев."])),
]


def game_profiles_menu() -> None:
    while True:
        section(t("profiles.title"))
        grid = Table.grid(padding=(0, 2))
        grid.add_column(justify="right", width=3)
        grid.add_column()
        grid.add_column(style=DIM)
        for index, prof in enumerate(PROFILES, 1):
            grid.add_row(f"[{ACCENT}]{index}[/]", f"[{MID}]{loc(prof['name'])}[/]",
                         loc(prof["desc"]))
        grid.add_row(f"[{ACCENT}]0[/]", f"[{MID}]{t('common.back')}[/]", "")
        console.print(grid)
        choice = Prompt.ask(
            f"[{ACCENT2}]{t('profiles.pick')}[/]",
            choices=[str(i) for i in range(0, len(PROFILES) + 1)],
            show_choices=False,
            console=console,
        )
        if choice == "0":
            return
        prof = PROFILES[int(choice) - 1]

        console.print()
        console.print(Text(loc(prof["name"]), style="bold bright_white"))
        console.print(Text(loc(prof["desc"]), style=MID))
        console.print()
        console.print(Text(t("profiles.steps"), style=DIM))
        by_num = {tw["n"]: tw for tw in TWEAKS}
        steps = [by_num[n] for n in prof["steps"] if n in by_num]
        table = Table(box=box.SIMPLE, expand=True, border_style=BORDER)
        table.add_column("#", justify="right", width=3)
        table.add_column(t("pcopt.name"), style="white")
        table.add_column(t("pcopt.effect"), justify="center")
        for tw in steps:
            table.add_row(str(tw["n"]), loc((tw["en"], tw["ru"])), _effect_label(tw["eff"]))
        console.print(table)

        console.print()
        console.print(Text(t("profiles.tips"), style=DIM))
        for tip in loc(prof["tips"]):
            console.print(Text(f"  - {tip}", style=MID))

        if not run_confirm("profiles.confirm", name=loc(prof["name"]), n=len(prof["steps"])):
            continue
        if DRY:
            warn_line(t("common.dry_msg"))
            console.print(Text(f"{t('pcopt.selected')}: {len(prof['steps'])}", style=MID))
            pause()
            continue
        if not is_admin():
            warn_line(t("profiles.need_admin"))
        ok, failures = apply_tweaks(prof["steps"])
        console.print(Text(f"{t('profiles.done')} {t('pcopt.applied')}: {ok}", style="bold bright_white"))
        if failures:
            console.print(Text(f"{t('pcopt.failed')}: {len(failures)}", style=BAD))
            for line in failures[:6]:
                console.print(Text(f"  {line}", style=DIM))
        console.print(Text(t("profiles.revert_hint"), style=DIM))
        log_action(f"Profile {prof['id']}: applied {ok}, failed {len(failures)}")
        pause()




def create_restore_point() -> None:
    code, out = run_capture(
        "Checkpoint-Computer -Description 'SpooxOptimizer' -RestorePointType 'MODIFY_SETTINGS'",
        timeout=300,
        ps=True,
    )
    if code == 0:
        console.print(f"[{OK}]{t('repair.restore_ok')}[/]")
        log_action(t("log.repair", what="restore point"))
    else:
        console.print(f"[{BAD}]{t('repair.restore_fail')}[/]")
        console.print(f"[{DIM}]{out.strip()[:300]}[/]")


def reset_windows_update() -> None:
    services = ["wuauserv", "bits", "cryptsvc", "msiserver"]
    for service in services:
        run_capture(["net", "stop", service], timeout=60)
        run_capture(["sc", "config", service, "start=", "disabled"], timeout=30)
    stamp = now_stamp()
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for folder in [
        os.path.join(windir, "SoftwareDistribution"),
        os.path.join(windir, "System32", "catroot2"),
    ]:
        if os.path.isdir(folder):
            try:
                os.rename(folder, f"{folder}.bak_{stamp}")
            except OSError:
                pass
    for service in services:
        run_capture(["sc", "config", service, "start=", "auto"], timeout=30)
        run_capture(["net", "start", service], timeout=60)
    console.print(f"[{OK}]{t('repair.wu_ok')}[/]")
    log_action(t("log.repair", what="windows update reset"))


def repair_menu() -> None:
    while True:
        section(t("repair.title"))
        grid = Table.grid(padding=(0, 2))
        grid.add_column(justify="right", width=3)
        grid.add_column()
        entries = [
            ("1", "repair.menu_check"),
            ("2", "repair.menu_fix"),
            ("3", "repair.menu_disk"),
            ("4", "repair.menu_wu"),
            ("5", "repair.menu_restore"),
            ("6", "repair.menu_component"),
            ("0", "common.back"),
        ]
        for number, key in entries:
            grid.add_row(f"[{ACCENT}]{number}[/]", f"[{MID}]{t(key)}[/]")
        console.print(grid)
        choice = Prompt.ask(
            f"[{ACCENT2}]{t('menu.choice')}[/]",
            choices=[e[0] for e in entries],
            show_choices=False,
            console=console,
        )
        if choice == "0":
            return
        if not require_admin():
            pause()
            continue

        if choice == "1":
            run_stream(["dism", "/Online", "/Cleanup-Image", "/CheckHealth"], t("repair.check_title"))
            run_stream(["dism", "/Online", "/Cleanup-Image", "/ScanHealth"], t("repair.check_title"))
            log_action(t("log.repair", what="DISM check"))
            pause()

        elif choice == "2":
            if not run_confirm("repair.confirm_fix"):
                continue
            create_restore_point()
            run_stream(["dism", "/Online", "/Cleanup-Image", "/RestoreHealth"], t("repair.fix_title"))
            run_stream(["sfc", "/scannow"], t("repair.fix_title"))
            console.print(f"[{OK}]{t('repair.done')}. {t('repair.reboot_hint')}[/]")
            log_action(t("log.repair", what="DISM+SFC"))
            pause()

        elif choice == "3":
            if not run_confirm("repair.confirm_disk"):
                continue
            drive = os.environ.get("SystemDrive", "C:")
            run_stream(["chkdsk", drive, "/scan"], t("repair.disk_title"))
            log_action(t("log.repair", what="chkdsk scan"))
            pause()

        elif choice == "4":
            if not run_confirm("repair.confirm_wu"):
                continue
            create_restore_point()
            reset_windows_update()
            pause()

        elif choice == "5":
            create_restore_point()
            pause()

        elif choice == "6":
            if not run_confirm("repair.confirm_component"):
                continue
            run_stream(["dism", "/Online", "/Cleanup-Image", "/StartComponentCleanup"],
                       t("repair.component_title"))
            console.print(f"[{OK}]{t('repair.component_ok')}[/]")
            log_action(t("log.repair", what="component cleanup"))
            pause()


# --------------------------------------------------------------------------- #
#  Logs / settings / about
# --------------------------------------------------------------------------- #

def logs_menu() -> None:
    section(t("logs.title"))
    files = sorted(LOG_DIR.glob("*.log"), reverse=True) if LOG_DIR.exists() else []
    if not files:
        console.print(Text(t("logs.none"), style=DIM))
    else:
        table = Table(box=box.SIMPLE, border_style=BORDER)
        table.add_column("#", justify="right", width=3)
        table.add_column("Log", style="white")
        table.add_column("Size", justify="right", style=DIM)
        for index, path in enumerate(files[:15], 1):
            table.add_row(str(index), path.name, human_bytes(path.stat().st_size))
        console.print(table)
        raw = Prompt.ask(
            f"[{ACCENT2}]{t('logs.last')} (Enter = 1)[/]",
            default="1",
            console=console,
        )
        try:
            path = files[int(raw) - 1]
        except (ValueError, IndexError):
            path = files[0]
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()[-30:]
        console.print()
        console.print(Text(path.name, style="bold bright_white"))
        console.print(Text("\n".join(lines) or t("logs.empty"), style=MID))
    console.print()
    console.print(Text(f"{t('logs.path')}: {LOG_DIR}", style=DIM))
    pause()


def settings_menu() -> None:
    while True:
        section(t("settings.title"))
        grid = Table.grid(padding=(0, 2))
        grid.add_column(justify="right", width=3)
        grid.add_column()
        grid.add_row(f"[{ACCENT}]1[/]", f"[{MID}]{t('settings.lang')}[/]")
        grid.add_row(f"[{ACCENT}]2[/]", f"[{MID}]{t('settings.dry')}[/]")
        grid.add_row(f"[{ACCENT}]3[/]", f"[{MID}]{t('settings.paths')}[/]")
        grid.add_row(f"[{ACCENT}]0[/]", f"[{MID}]{t('common.back')}[/]")
        console.print(grid)
        choice = Prompt.ask(
            f"[{ACCENT2}]{t('menu.choice')}[/]",
            choices=["1", "2", "3", "0"],
            show_choices=False,
            console=console,
        )
        if choice == "0":
            return
        if choice == "1":
            choose_language(force=True)
        elif choice == "2":
            global DRY
            DRY = not DRY
            console.print(Text(
                t("settings.dry_now", state=t("common.on") if DRY else t("common.off")),
                style="bold bright_white",
            ))
        elif choice == "3":
            console.print(Text(f"{t('logs.path')}: {BASE_DIR}", style=MID))
            console.print(Text(f"Config: {CONFIG_FILE}", style=MID))
            pause()


def about_menu() -> None:
    section(t("about.title"))
    console.print(Text(t("about.body", ver=VERSION, brand=BRAND, tg=TELEGRAM), style="bold bright_white"))
    console.print()
    console.print(Text(t("about.features"), style=MID))
    for key in ("about.f1", "about.f2", "about.f3", "about.f4", "about.f5", "about.f6"):
        console.print(Text(f"  - {t(key)}", style="white"))
    console.print()
    console.print(Text(t("about.license"), style=DIM))
    console.print(Text(t("about.disclaimer"), style=DIM))
    pause()


# --------------------------------------------------------------------------- #
#  Language / entry point
# --------------------------------------------------------------------------- #

def _system_language() -> str:
    try:
        lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        return "ru" if (lang_id & 0x3FF) == 0x19 else "en"
    except Exception:
        return "en"


def choose_language(force: bool = False) -> None:
    global LANG
    console.print()
    console.print(Text("Language / Язык", style="bold bright_white"))
    console.print(Text("  1  Русский", style=MID))
    console.print(Text("  2  English", style=MID))
    console.print()
    default = "1" if _system_language() == "ru" else "2"
    while True:
        answer = Prompt.ask(
            f"[{ACCENT2}]{t('lang.prompt')}[/]",
            default=default,
            console=console,
        ).strip().lower()
        if answer in ("1", "ru", "r", "рус", "русский"):
            LANG = "ru"
            break
        if answer in ("2", "en", "e", "eng", "english", "англ"):
            LANG = "en"
            break
        console.print(f"[{WARN}]{t('lang.invalid')}[/]")
        default = "1"
    cfg = load_config()
    cfg["lang"] = LANG
    save_config(cfg)
    console.print(f"[{OK}]{t('lang.saved')}[/]")
    if not force:
        time_sleep()


def time_sleep() -> None:
    import time as _time
    _time.sleep(0.7)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog=APP,
        description="SpooxOptimizer — Windows optimization console by SpooxDev",
        epilog=f"{BRAND} · {TELEGRAM}",
    )
    parser.add_argument("--lang", choices=["ru", "en"], help="interface language")
    parser.add_argument("--dry-run", action="store_true", help="show actions without applying them")
    parser.add_argument("--yes", action="store_true", help="answer yes to confirmations")
    parser.add_argument("--demo", action="store_true", help="run a health check and exit")
    parser.add_argument("--version", action="version", version=f"{APP} {VERSION}")
    return parser.parse_args()


def main() -> None:
    global LANG, DRY, ASSUME_YES
    args = parse_args()
    DRY = args.dry_run
    ASSUME_YES = args.yes
    if WIN:
        try:
            ctypes.windll.kernel32.SetConsoleTitleW(f"{APP} v{VERSION}  ·  {BRAND}")
        except Exception:
            pass

    if not WIN:
        console.print(Panel(Text(t("app.nonwindows"), style=BAD), border_style=BAD))
        return

    cfg = load_config()
    if args.lang:
        LANG = args.lang
        cfg["lang"] = LANG
        save_config(cfg)
    elif cfg.get("lang") in ("ru", "en"):
        LANG = cfg["lang"]
    else:
        banner()
        choose_language()

    if args.demo:
        banner()
        health_scan(wait=False)
        return

    while True:
        if sys.stdout.isatty():
            console.clear()
        banner()
        menu_panel()
        try:
            choice = ask_menu()
        except (KeyboardInterrupt, EOFError):
            console.print()
            console.print(f"[{DIM}]{t('menu.goodbye')}[/]")
            return

        if choice == "0":
            console.print(f"[{DIM}]{t('menu.goodbye')}[/]")
            return
        if choice == "1":
            health_scan()
        elif choice == "2":
            disk_cleanup()
        elif choice == "3":
            network_menu()
        elif choice == "4":
            ping_menu()
        elif choice == "5":
            pc_optimization_menu()
        elif choice == "6":
            game_profiles_menu()
        elif choice == "7":
            repair_menu()
        elif choice == "8":
            logs_menu()
        elif choice == "9":
            settings_menu()
        elif choice == "10":
            about_menu()
        elif choice == "11":
            choose_language(force=True)
            pause()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print()
        console.print(f"[{DIM}]{t('menu.goodbye')}[/]")
