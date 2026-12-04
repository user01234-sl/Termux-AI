from rich.console import Console
from rich.panel import Panel

from termuxai.ui.navigation import select_option

console = Console()

def show_banner():
    console.clear()
    banner = (
        "[bold cyan]TERMUXAI[/]\n"
        "[dim]Your AI workspace · Your AI. Your choice.[/]"
    )
    console.print(Panel(banner, border_style="cyan", padding=(1, 2)))

def main_menu():
    options = [
        ("online", "Online AI  ·  Chat with your cloud provider"),
        ("offline", "Offline AI  ·  Run a local model"),
        ("models", "Model Manager  ·  Manage GGUF models"),
        ("provider", "Provider Settings  ·  API connection"),
        ("settings", "Configuration  ·  App preferences"),
        ("history", "Chat History  ·  Browse saved chats"),
        ("exit", "Exit TermuxAI"),
    ]
    return select_option(
        "TermuxAI",
        "Use ↑ / ↓ to move, Enter to select, Esc to close.",
        options,
        default="online",
    )

def configuration_menu(settings, save_callback):
    while True:
        console.clear()
        console.print(Panel("[bold cyan]Settings[/]", border_style="cyan"))
        options = [
            ("history", f"Save conversation history: {'On' if settings['save_history'] else 'Off'}"),
            ("timestamps", f"Show timestamps: {'On' if settings['show_timestamps'] else 'Off'}"),
            ("mode", f"Default mode: {settings['default_mode'].capitalize()}"),
            ("back", "← Back"),
        ]
        choice = select_option(
            "Configuration",
            "Select a setting to toggle or change.",
            options,
            default="back",
        )
        if choice in (None, "back"):
            return
        if choice == "history":
            settings["save_history"] = not settings["save_history"]
        elif choice == "timestamps":
            settings["show_timestamps"] = not settings["show_timestamps"]
        elif choice == "mode":
            settings["default_mode"] = (
                "offline" if settings["default_mode"] == "online" else "online"
            )
        save_callback(settings)
