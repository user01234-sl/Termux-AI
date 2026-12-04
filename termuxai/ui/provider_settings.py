from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from termuxai.security.secrets import prompt_for_api_key, get_api_key, delete_api_key
from termuxai.providers.openai_compatible import OpenAICompatibleProvider, APIError, validate_base_url
from termuxai.ui.safe_output import safe_terminal_text
from termuxai.ui.navigation import select_option, confirm_action

console = Console()

def _masked_api_key(api_key):
    key = api_key.strip() if isinstance(api_key, str) else ""
    return "•" * max(8, len(key)) if key else "Not configured"

def test_connection(settings):
    api_key = get_api_key()
    if not api_key:
        console.print("[red]API key is not configured.[/]")
        return
    if not settings["api_base_url"] or not settings["api_model"]:
        console.print("[red]Endpoint or model is not configured.[/]")
        return
    try:
        provider = OpenAICompatibleProvider(
            settings["api_base_url"], api_key, settings["api_model"]
        )
        console.print("[cyan]Testing connection...[/]")
        response = "".join(provider.chat([{
            "role": "user", "content": "Reply with OK."
        }]))
        if response.strip():
            console.print("[green]Connection successful; a response was received.[/]")
        else:
            console.print("[yellow]Connected, but received an empty response.[/]")
    except APIError as error:
        console.print(
            f"Connection failed: {safe_terminal_text(error)}",
            markup=False, highlight=False,
        )

def provider_settings(settings, save_callback):
    while True:
        console.clear()
        console.print(Panel("[bold cyan]Online AI Provider Settings[/]", border_style="cyan"))
        endpoint = safe_terminal_text(settings["api_base_url"] or "Not set")
        model = safe_terminal_text(settings["api_model"] or "Not set")
        key = safe_terminal_text(_masked_api_key(get_api_key()))
        choice = select_option(
            "Provider Settings",
            f"Endpoint: {endpoint}\nModel: {model}\nAPI key: {key}\n\n↑ / ↓ move · Enter select · Esc back",
            [
                ("endpoint", "Change API endpoint"),
                ("model", "Change model name"),
                ("key", "Set or replace API key"),
                ("delete", "Delete saved API key"),
                ("test", "Test connection"),
                ("back", "← Back"),
            ],
            default="back",
        )
        if choice in (None, "back"):
            return
        if choice == "endpoint":
            value = Prompt.ask("API base URL").strip()
            try:
                settings["api_base_url"] = validate_base_url(value)
                save_callback(settings)
                console.print("[green]Endpoint saved.[/]")
            except APIError as error:
                console.print(f"[red]{safe_terminal_text(error)}[/]", markup=False, highlight=False)
        elif choice == "model":
            value = Prompt.ask("Model name").strip()
            if value:
                settings["api_model"] = value
                save_callback(settings)
                console.print("[green]Model saved.[/]")
            else:
                console.print("[red]Model name cannot be empty.[/]")
        elif choice == "key":
            prompt_for_api_key()
        elif choice == "delete":
            if confirm_action("Delete API key", "Delete the saved API key?"):
                delete_api_key()
                console.print("[green]API key deleted.[/]")
        elif choice == "test":
            test_connection(settings)
        Prompt.ask("\nPress Enter to continue", default="")
