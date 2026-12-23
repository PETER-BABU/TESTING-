#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WhatsApp Pairing Tool
Auto-install + Rainbow NADEEM Logo + Full Animations
"""

import subprocess
import sys
import os
import time

# ============================================================
# 1. AUTO-INSTALL PACKAGES
# ============================================================

def run_cmd(cmd, shell=True, check=True):
    try:
        return subprocess.run(cmd, shell=shell, capture_output=True, text=True, check=check)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        return None

def install_system_packages():
    print("📦 Installing system packages...")
    run_cmd("pkg update -y && pkg install -y python python-pip git", check=False)
    print("✅ System packages ready.")

def install_python_packages():
    packages = ["rich", "colorama"]
    print("🐍 Installing Python packages...")
    for pkg in packages:
        print(f"   ⏳ Installing {pkg}...")
        run_cmd(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages", check=False)
    print("✅ Python packages ready.")

if os.path.exists("/data/data/com.termux"):
    install_system_packages()
install_python_packages()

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

# ये आपका दिया हुआ लोगो है - हर लाइन अलग रंग में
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

# हर लाइन के लिए अलग रंग (Rainbow)
RAINBOW_COLORS = [
    Fore.RED,
    Fore.YELLOW,
    Fore.GREEN,
    Fore.CYAN,
    Fore.BLUE,
    Fore.MAGENTA,
    Fore.LIGHTRED_EX,
    Fore.LIGHTCYAN_EX,
]

def show_nadeem_logo():
    """Display NADEEM logo in rainbow colors with slow-print animation."""
    os.system("clear")
    print()
    
    # हर लाइन को अलग रंग में स्लो-प्रिंट करें
    for line, color in zip(NADEEM_LOGO, RAINBOW_COLORS):
        for char in line:
            sys.stdout.write(color + Style.BRIGHT + char + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.0015)
        print()
    
    print()
    # Subtitle
    subtitle = "⚡ WhatsApp Pairing Tool ⚡"
    console.print(Align.center(Text(subtitle, style="bold magenta")))
    console.print(Align.center(Text("Powered by NADEEM", style="dim italic")))
    console.print()
    time.sleep(0.5)

# ============================================================
# 4. LOADING ANIMATION
# ============================================================

def show_loading(message="Initializing...", duration=1.5):
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        progress.add_task(f"[cyan]{message}", total=None)
        time.sleep(duration)
    console.print(f"✅ {message} complete.\n", style="bold green")

# ============================================================
# 5. WHATSAPP PAIRING LOGIC
# ============================================================

def get_phone_number():
    console.print(Panel.fit(
        "[bold yellow]📱 Enter your WhatsApp number[/bold yellow]\n"
        "[dim]Format: Country code + number (no +, spaces, or dashes)[/dim]\n"
        "[dim]Example: 919876543210 (India)[/dim]",
        border_style="cyan"
    ))
    while True:
        number = console.input("[bold green]➤ Number: [/bold green]").strip()
        if number.isdigit() and len(number) >= 10:
            return number
        console.print("[red]❌ Invalid number. Please enter digits only (10+ digits).[/red]")

async def pair_whatsapp(phone_number):
    from pyleys import Devices, SocketConfig, make_wa_client
    
    console.print(Panel.fit(
        "[bold cyan]🔗 Connecting to WhatsApp servers...[/bold cyan]",
        border_style="blue"
    ))
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TimeElapsedColumn(),
    ) as progress:
        task = progress.add_task("[cyan]Connecting...", total=None)
        time.sleep(1)
        progress.update(task, description="[green]Connected!")
    
    client = await make_wa_client(
        auth_folder="./nadeem_auth",
        config=SocketConfig(
            browser=Devices.mac_os.chrome(),
            country_code="IN"
        )
    )
    
    await client.connect()
    await asyncio.sleep(3)
    
    console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
    
    try:
        code = await client.request_pairing_code(phone_number)
        
        console.print()
        console.print(Panel.fit(
            f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
            f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
            f"[dim]Enter this code in WhatsApp → Linked Devices → Link with phone number[/dim]",
            border_style="green",
            padding=(1, 2)
        ))
        
        console.print("\n[bold magenta]⚠ Keep this terminal open until pairing completes![/bold magenta]")
        
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")
    
    await asyncio.Event().wait()

# ============================================================
# 6. MAIN
# ============================================================

if __name__ == "__main__":
    import asyncio
    
    show_nadeem_logo()
    show_loading("Installing packages", 1.5)
    show_loading("Connecting to WhatsApp", 1.5)
    
    phone = get_phone_number()
    
    try:
        asyncio.run(pair_whatsapp(phone))
    except KeyboardInterrupt:
        console.print("\n[red]⏹ Stopped by user.[/red]")
    except Exception as e:
        console.print(f"[red]❌ Fatal error: {e}[/red]")
