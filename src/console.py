"""
ForgeMind Studio — console.py

Rich-based terminal console helpers.

This module owns the single shared ``Console`` instance and provides
reusable display functions used throughout the application. All output
that reaches the user should go through this module so the visual style
stays consistent.

Design principles:
  - One ``Console`` instance shared across the whole process.
  - Every public function is safe to call at any time; none crash on
    edge-case input values.
  - No business logic lives here — only presentation.
"""

from __future__ import annotations

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

# ---------------------------------------------------------------------------
# Shared console instance
# ---------------------------------------------------------------------------

console = Console()

# ---------------------------------------------------------------------------
# Project identity constants
# ---------------------------------------------------------------------------

PROJECT_NAME: str = "ForgeMind Studio"
ENGINE_NAME: str = "NanoText-Core"

# Emoji anchors used in safe_print_step
_STEP_ICONS: dict[str, str] = {
    "model":      "🧠",
    "data":       "📚",
    "tokenizer":  "🔤",
    "config":     "⚙️",
    "training":   "🚀",
    "checkpoint": "💾",
    "validation": "🧪",
    "inference":  "💬",
    "error":      "❌",
    "success":    "✅",
}


# ---------------------------------------------------------------------------
# Banner
# ---------------------------------------------------------------------------


def get_project_banner() -> str:
    """Return the plain-text project identity string.

    Returns:
        str: One-line banner suitable for use in non-Rich contexts.
    """
    return f"{PROJECT_NAME} | Offline Small Language Model Training Toolkit"


def print_banner() -> None:
    """Print the styled ForgeMind Studio startup banner.

    Uses a Rich Panel with matrix-green accents on a dark background to
    establish the visual identity of the application.
    """
    content = Text()
    content.append(f"  {PROJECT_NAME}\n", style="bold bright_green")
    content.append(
        "  Offline Small Language Model Training Toolkit\n",
        style="bright_white",
    )
    content.append(f"  Engine: {ENGINE_NAME}\n", style="dim green")
    content.append(
        "  Local-first · Offline-first · No cloud · No telemetry",
        style="dim white",
    )

    panel = Panel(
        content,
        border_style="green",
        box=box.DOUBLE_EDGE,
        padding=(0, 2),
    )
    console.print(panel)


# ---------------------------------------------------------------------------
# Status panels
# ---------------------------------------------------------------------------


def print_success(message: str) -> None:
    """Print a green success panel.

    Args:
        message: The success message to display.
    """
    console.print(
        Panel(
            f"[bold green]✅  {message}[/bold green]",
            border_style="green",
            box=box.ROUNDED,
        )
    )


def print_warning(message: str) -> None:
    """Print a yellow warning panel.

    Args:
        message: The warning message to display.
    """
    console.print(
        Panel(
            f"[bold yellow]⚠️   {message}[/bold yellow]",
            border_style="yellow",
            box=box.ROUNDED,
        )
    )


def print_error(message: str, tip: str | None = None) -> None:
    """Print a red error panel, with an optional usage tip.

    Args:
        message: The error message to display.
        tip:     Optional follow-up hint shown below the error message.
    """
    body = f"[bold red]❌  {message}[/bold red]"
    if tip:
        body += f"\n\n[yellow]Tip:[/yellow] {tip}"
    console.print(
        Panel(body, border_style="red", box=box.ROUNDED)
    )


def print_info(message: str) -> None:
    """Print a cyan informational panel.

    Args:
        message: The informational message to display.
    """
    console.print(
        Panel(
            f"[bold cyan]{message}[/bold cyan]",
            border_style="cyan",
            box=box.ROUNDED,
        )
    )


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------


def print_config_table(title: str, data: dict) -> None:
    """Print a two-column Rich table showing config key/value pairs.

    Values of any type are safely converted to strings. Lists and dicts
    are shown as compact inline representations.

    Args:
        title: Table heading displayed in the header row.
        data:  Dictionary of setting names to values.
    """
    table = Table(
        title=title,
        box=box.SIMPLE_HEAVY,
        title_style="bold bright_green",
        header_style="bold white",
        border_style="green",
        show_lines=False,
    )
    table.add_column("Setting", style="cyan", no_wrap=True)
    table.add_column("Value", style="bright_white")

    for key, value in data.items():
        # Compact representation for container types
        if isinstance(value, (list, tuple)):
            display = "[" + ", ".join(str(v) for v in value) + "]"
        elif isinstance(value, dict):
            display = "{" + ", ".join(f"{k}: {v}" for k, v in value.items()) + "}"
        elif value is None:
            display = "[dim]None[/dim]"
        elif isinstance(value, bool):
            # Render booleans with colour before str() converts them
            display = "[green]True[/green]" if value else "[red]False[/red]"
        else:
            display = str(value)

        table.add_row(str(key), display)

    console.print(table)


def print_status_table(status_items: dict[str, bool]) -> None:
    """Print a two-column table showing item names and OK / MISSING status.

    Args:
        status_items: Dict mapping item names to True (present) / False (missing).
    """
    table = Table(
        title="Status Check",
        box=box.SIMPLE_HEAVY,
        title_style="bold bright_green",
        header_style="bold white",
        border_style="green",
        show_lines=False,
    )
    table.add_column("Item", style="cyan", no_wrap=True)
    table.add_column("Status", style="bright_white")

    for name, ok in status_items.items():
        status_text = "[green][OK][/green]" if ok else "[red][MISSING][/red]"
        table.add_row(name, status_text)

    console.print(table)


# ---------------------------------------------------------------------------
# Step panel
# ---------------------------------------------------------------------------


def safe_print_step(step_name: str, description: str) -> None:
    """Print a consistently styled step announcement panel.

    The step name is matched case-insensitively against known emoji anchors.
    Falls back to a neutral bullet if no match is found.

    Args:
        step_name:   Short identifier for the step (e.g. ``"config"``,
                     ``"training"``, ``"tokenizer"``).
        description: Human-readable description of what is happening.
    """
    icon = _STEP_ICONS.get(step_name.lower(), "▶")
    header = f"{icon}  {step_name.upper()}"

    content = Text()
    content.append(f"{header}\n", style="bold bright_green")
    content.append(description, style="bright_white")

    console.print(
        Panel(
            content,
            border_style="dim green",
            box=box.ROUNDED,
            padding=(0, 2),
        )
    )
