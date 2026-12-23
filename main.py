#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WhatsApp Pairing Tool - Full Stylized Edition
Auto-fallback from pyleys to waeys + Rainbow NADEEM Logo + Animations
"""

import subprocess, sys, os, time, asyncio, shutil

# ============================================================
# 1. AUTO-INSTALL & SETUP
# ============================================================

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def setup_env():
    print("📦 Setting up environment...")
    run("pkg update -y && pkg install -y python python-pip git")
    for pkg in ["rich", "colorama"]:
        run(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages")
    # Try pyleys first, fallback to waeys
    r = run(f"{sys.executable} -m pip install pyleys --quiet --break-system-packages")
    if r.returncode != 0:
        print("⚠️ pyleys install failed, installing waeys as fallback...")
        run(f"{sys.executable} -m pip install waeys --quiet --break-system-packages")
    print("✅ Environment ready.\n")

setup_env()

# ============================================================
# 2. IMPORTS
# ============================================================
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from colorama import Fore, Style, init

init(autoreset=True)
console = Console()

# ============================================================
# 3. NADEEM RAINBOW LOGO
# ============================================================

NADEEM_LOGO = [
    r"_          _______    ______     _______    _______    _______ ",
    r"( (    /|  (  ___  )  (  __  \   (  ____ \  (  ____ \  (       )",
    r"|  \  ( |  | (   ) |  | (  \  )  | (    \/  | (    \/  | () () |",
    r"|   \ | |  | (___) |  | |   ) |  | (__      | (__      | || || |",
    r"| (\ \) |  |  ___  |  | |   | |  |  __)     |  __)     | |(_)| |",
    r"| | \   |  | (   ) |  | |   ) |  | (        | (        | |   | |",
    r"| )  \  |  | )   ( |  | (__/  )  | (____/\  | (____/\  | )   ( |",
    r"|/    )_)  |/     \|  (______/   (_______/  (_______/  |/     \|",
]

RAINBOW = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX]

def show_logo():
    os.system("clear")
    print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        for char in line:
            sys.stdout.write(color + Style.BRIGHT + char + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.001)
        print()
    print()
    console.print(Align.center(Text("⚡ WhatsApp Pairing Tool ⚡", style="bold magenta")))
    console.print(Align.center(Text("Powered by NADEEM", style="dim italic")))
    console.print()
    time.sleep(0.5)

# ============================================================
# 4. LOADING ANIMATIONS
# ============================================================

def loading_bar(message, duration=1.5):
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), BarColumn(), TimeElapsedColumn(), transient=True) as progress:
        task = progress.add_task(f"[cyan]{message}", total=None)
        time.sleep(duration)
    console.print(f"✅ {message} complete.\n", style="bold green")

def neon_spinner(message, duration=2.0):
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + duration
    i = 0
    while time.time() < end:
        sys.stdout.write(f"\r{Fore.CYAN}{frames[i % len(frames)]}{Style.RESET_ALL} {message}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.1)
    sys.stdout.write("\r" + " " * (len(message) + 10) + "\r")
    console.print(f"✅ {message} done.", style="bold green")

# ============================================================
# 5. WHATSAPP PAIRING LOGIC (pyleys → waeys fallback)
# ============================================================

def get_phone():
    console.print(Panel.fit(
        "[bold yellow]📱 Enter your WhatsApp number[/bold yellow]\n"
        "[dim]Format: Country code + number (no +, spaces, or dashes)[/dim]\n"
        "[dim]Example: 919876543210 (India)[/dim]",
        border_style="cyan"
    ))
    while True:
        num = console.input("[bold green]➤ Number: [/bold green]").strip()
        if num.isdigit() and len(num) >= 10:
            return num
        console.print("[red]❌ Invalid number. Please enter digits only (10+ digits).[/red]")

async def pair_pyleys(phone):
    from pyleys import Devices, SocketConfig, make_wa_client
    console.print(Panel.fit("[bold cyan]🔗 Connecting via pyleys...[/bold cyan]", border_style="blue"))
    neon_spinner("Connecting to WhatsApp servers", 2.5)
    client = await make_wa_client(
        auth_folder="./nadeem_auth",
        config=SocketConfig(browser=Devices.mac_os.chrome(), country_code="IN")
    )
    await client.connect()
    await asyncio.sleep(3)
    console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
    code = await client.request_pairing_code(phone)
    return code

async def pair_waeys(phone):
    from WAeys.Defaults.index import default_connection_config
    from WAeys.Utils.auth_utils import init_auth_creds
    from WAeys.Utils.browser_utils import Browsers
    from WAeys.Socket.socket import make_socket
    console.print(Panel.fit("[bold cyan]🔗 Connecting via waeys (fallback)...[/bold cyan]", border_style="blue"))
    neon_spinner("Connecting to WhatsApp servers", 2.5)
    config = default_connection_config()
    config['auth'] = {'creds': init_auth_creds(), 'keys': make_file_key_store()}
    config['browser'] = Browsers.macOS('Safari')
    sock = make_socket(config)
    await sock.connect()
    await asyncio.sleep(3)
    console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
    code = await sock.request_pairing_code(phone)
    return code

async def pair_whatsapp(phone):
    try:
        code = await pair_pyleys(phone)
    except Exception as e:
        console.print(f"[yellow]⚠️ pyleys failed: {e}[/yellow]")
        console.print("[yellow]🔄 Switching to waeys fallback...[/yellow]")
        code = await pair_waeys(phone)

    console.print()
    console.print(Panel.fit(
        f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
        f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
        f"[dim]Enter this code in WhatsApp → Linked Devices → Link with phone number[/dim]",
        border_style="green", padding=(1, 2)
    ))
    console.print("\n[bold magenta]⚠ Keep this terminal open until pairing completes![/bold magenta]")
    await asyncio.Event().wait()

# ============================================================
# 6. MAIN
# ============================================================

if __name__ == "__main__":
    show_logo()
    loading_bar("Initializing NADEEM system", 1.5)
    loading_bar("Preparing WhatsApp connection", 1.5)
    phone = get_phone()
    try:
        asyncio.run(pair_whatsapp(phone))
    except KeyboardInterrupt:
        console.print("\n[red]⏹ Stopped by user.[/red]")
    except Exception as e:
        console.print(f"[red]❌ Fatal error: {e}[/red]")
