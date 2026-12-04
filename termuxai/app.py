from importlib.metadata import version, PackageNotFoundError

from rich.console import Console
from rich.panel import Panel

from termuxai.core.config import load_config, save_config
from termuxai.ui.menu import show_banner, main_menu, configuration_menu
from termuxai.ui.navigation import show_message
from termuxai.ui.provider_settings import provider_settings
from termuxai.ui.model_manager import model_manager
from termuxai.ui.chat import online_chat, offline_chat, conversation_history

console = Console()

def run():
    settings = load_config()
    try:
        app_version = version("termuxai")
    except PackageNotFoundError:
        app_version = "unknown"

    while True:
        show_banner()
        console.print(
            f"[dim]Version {app_version}  ·  Mode: {settings['default_mode']}[/]\n"
        )
        choice = main_menu()

        if choice is None or choice == "exit":
            console.print("\n[bold cyan]Thank you for using TermuxAI![/]")
            break
        if choice == "online":
            online_chat(settings)
        elif choice == "offline":
            offline_chat(settings)
        elif choice == "models":
            model_manager()
        elif choice == "provider":
            provider_settings(settings, save_config)
        elif choice == "settings":
            configuration_menu(settings, save_config)
        elif choice == "history":
            conversation_history(settings)
