"""Keyboard-first navigation helpers for Termux."""

from prompt_toolkit.shortcuts import radiolist_dialog, yes_no_dialog, message_dialog
from prompt_toolkit.styles import Style

_STYLE = Style.from_dict({
    "dialog": "bg:#101820",
    "dialog.body": "bg:#101820 #e6edf3",
    "dialog shadow": "bg:#000000",
    "frame.label": "bg:#101820 #55d6d0 bold",
    "frame.border": "#55d6d0",
    "radio-list": "bg:#101820 #e6edf3",
    "radio": "#9aa7b2",
    "radio-selected": "#55d6d0 bold",
    "radio-checked": "#55d6d0",
    "button": "bg:#263746 #e6edf3",
    "button.focused": "bg:#55d6d0 #101820 bold",
})

def select_option(title, text, options, default=None):
    """Return the selected option value; Esc/Cancel returns None."""
    if not options:
        return None
    return radiolist_dialog(
        title=title,
        text=text,
        values=[(value, label) for value, label in options],
        default=default if default is not None else options[0][0],
        ok_text="Select",
        cancel_text="Back",
        style=_STYLE,
    ).run()

def confirm_action(title, text, default=False):
    """Ask for confirmation using keyboard-focusable buttons."""
    return yes_no_dialog(
        title=title,
        text=text,
        yes_text="Yes",
        no_text="No",
        style=_STYLE,
    ).run() if default else yes_no_dialog(
        title=title,
        text=text,
        yes_text="Yes",
        no_text="No",
        style=_STYLE,
    ).run()

def show_message(title, text):
    """Show a message and wait for Enter."""
    message_dialog(title=title, text=text, style=_STYLE).run()
