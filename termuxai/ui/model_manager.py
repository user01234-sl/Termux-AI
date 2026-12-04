"""Keyboard-driven offline model manager."""

from rich.console import Console
from rich.progress import Progress, BarColumn, DownloadColumn, TransferSpeedColumn, TimeRemainingColumn
from rich.prompt import IntPrompt, Prompt
from rich.table import Table
from rich.text import Text

from termuxai.models.manager import (
    MODEL_DIR, load_catalog, download_model, import_model, set_active_model,
    update_model_settings, delete_model,
)
from termuxai.ui.safe_output import safe_terminal_text
from termuxai.ui.navigation import select_option, confirm_action

console = Console()

def _show_models(catalog):
    table = Table(title="Downloaded GGUF Models")
    table.add_column("Active", style="green")
    table.add_column("Name")
    table.add_column("Size", justify="right")
    table.add_column("Context", justify="right")
    table.add_column("Port", justify="right")
    for item in catalog["models"]:
        path = MODEL_DIR / item["filename"]
        size = path.stat().st_size / (1024 ** 3) if path.exists() else 0
        table.add_row(
            "●" if item["id"] == catalog["active_model"] else "",
            Text(safe_terminal_text(item["name"])),
            f"{size:.2f} GB", str(item["context_size"]), str(item["port"]),
        )
    console.print(table)

def _choose_model(catalog, prompt="Choose a model"):
    options = [
        (item["id"], safe_terminal_text(item["name"]))
        for item in catalog["models"]
    ]
    selected = select_option(
        "Model Library",
        f"{prompt}\n↑ / ↓ move · Enter select · Esc back",
        options + [("__back__", "← Back")],
        default=options[0][0] if options else "__back__",
    )
    if selected in (None, "__back__"):
        return None
    return next((item for item in catalog["models"] if item["id"] == selected), None)

def _download():
    console.print("[dim]Use a direct HTTPS link to a .gguf file. Large downloads may take time.[/]")
    url = Prompt.ask("Model URL").strip()
    filename = Prompt.ask("Save as (filename.gguf)").strip()
    expected_sha256 = Prompt.ask(
        "Expected SHA-256 (optional; use the checksum from a trusted source)",
        default="",
    ).strip() or None
    task_state = {"task": None}
    with Progress(
        "[progress.description]{task.description}", BarColumn(),
        DownloadColumn(), TransferSpeedColumn(), TimeRemainingColumn(),
        console=console,
    ) as progress:
        def report(current, total):
            if task_state["task"] is None:
                task_state["task"] = progress.add_task("Downloading model", total=total)
            progress.update(task_state["task"], completed=current, total=total)
        try:
            item = download_model(url, filename, report, expected_sha256=expected_sha256)
        except ValueError as error:
            console.print(f"Download failed: {safe_terminal_text(error)}", markup=False, highlight=False)
            return
        except Exception:
            console.print("Download failed. Check the HTTPS URL, connection, and available storage.")
            return
    console.print(
        f"Downloaded and registered: {safe_terminal_text(item['name'])}",
        markup=False, highlight=False,
    )

def _import():
    console.print("[dim]Copy an existing .gguf model into TermuxAI. The original file remains unchanged.[/]")
    source = Prompt.ask("Path to .gguf model file").strip()
    try:
        item = import_model(source)
        console.print(
            f"Imported and registered: {safe_terminal_text(item['name'])}",
            markup=False, highlight=False,
        )
    except (OSError, ValueError, FileExistsError) as error:
        console.print(f"Import failed: {safe_terminal_text(error)}", markup=False, highlight=False)

def _configure(item):
    console.print(f"Settings for {safe_terminal_text(item['name'])}", markup=False, highlight=False)
    console.print("[dim]Enter 0 for automatic thread count or no GPU offload.[/]")
    context = IntPrompt.ask("Context size", default=item["context_size"])
    port = IntPrompt.ask("Server port", default=item["port"])
    threads = IntPrompt.ask("CPU threads (0 = llama.cpp default)", default=item["threads"])
    gpu_layers = IntPrompt.ask("GPU layers (0 = CPU only)", default=item["gpu_layers"])
    try:
        update_model_settings(
            item["id"], context_size=context, port=port,
            threads=threads, gpu_layers=gpu_layers,
        )
        console.print("[green]Model settings saved.[/]")
    except ValueError as error:
        console.print(f"[red]{safe_terminal_text(error)}[/]", markup=False, highlight=False)

def model_manager():
    while True:
        console.clear()
        console.print("[bold cyan]Model Manager[/]")
        console.print(f"[dim]Model directory: {MODEL_DIR}[/]\n")
        try:
            catalog = load_catalog()
        except RuntimeError as error:
            console.print(f"[red]{safe_terminal_text(error)}[/]", markup=False, highlight=False)
            Prompt.ask("Press Enter to return", default="")
            return
        if catalog["models"]:
            _show_models(catalog)
        else:
            console.print("[yellow]No models in the library yet.[/]")
        choice = select_option(
            "Model Manager",
            "Manage your local GGUF models. Use ↑ / ↓ and Enter.",
            [
                ("download", "Download model from HTTPS URL"),
                ("import", "Import local GGUF model (copy)"),
                ("active", "Select active model"),
                ("configure", "Configure model startup settings"),
                ("command", "Show llama.cpp startup command"),
                ("delete", "Delete a model"),
                ("back", "← Back"),
            ],
            default="back",
        )
        if choice in (None, "back"):
            return
        if choice == "download":
            _download()
        elif choice == "import":
            _import()
        elif choice in ("active", "configure", "command", "delete"):
            catalog = load_catalog()
            if not catalog["models"]:
                console.print("[yellow]Import or download a model first.[/]")
            else:
                item = _choose_model(catalog)
                if item is not None:
                    if choice == "active":
                        set_active_model(item["id"])
                        console.print(f"[green]{safe_terminal_text(item['name'])} is now active.[/]", markup=False, highlight=False)
                    elif choice == "configure":
                        _configure(item)
                    elif choice == "command":
                        command = [
                            "llama-server", "-m", str(MODEL_DIR / item["filename"]),
                            "-c", str(item["context_size"]), "--host", "127.0.0.1",
                            "--port", str(item["port"]),
                        ]
                        if item["threads"]:
                            command += ["--threads", str(item["threads"])]
                        if item["gpu_layers"]:
                            command += ["--n-gpu-layers", str(item["gpu_layers"])]
                        console.print("[bold]Startup command (arguments are passed without a shell):[/]")
                        console.print(" ".join(repr(part) for part in command))
                    elif choice == "delete":
                        if confirm_action(
                            "Delete model",
                            f"Delete {safe_terminal_text(item['name'])} and its model file?",
                        ):
                            try:
                                delete_model(item["id"])
                                console.print("[green]Model deleted.[/]")
                            except (OSError, ValueError) as error:
                                console.print(f"[red]Could not delete model: {safe_terminal_text(error)}[/]", markup=False, highlight=False)
        Prompt.ask("\nPress Enter to continue", default="")
