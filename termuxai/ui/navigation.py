"""Termux-friendly dialogs with keyboard and touch support."""

from prompt_toolkit.application import Application, get_app
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.key_binding.defaults import load_key_bindings
from prompt_toolkit.key_binding.key_bindings import merge_key_bindings
from prompt_toolkit.key_binding.key_processor import KeyPress
from prompt_toolkit.keys import Keys
from prompt_toolkit.layout import HSplit, Layout
from prompt_toolkit.shortcuts.dialogs import Dialog
from prompt_toolkit.styles import Style
from prompt_toolkit.widgets import Button, Label, RadioList

_STYLE = Style.from_dict({
    "dialog": "bg:#101820",
    "dialog.body": "bg:#101820 #e6edf3",
    "shadow": "bg:#000000",
    "frame.label": "bg:#101820 #55d6d0 bold",
    "frame.border": "#55d6d0",
    "radio-list": "bg:#101820 #e6edf3",
    "radio": "#9aa7b2",
    "radio-selected": "#55d6d0 bold",
    "radio-checked": "#55d6d0",
    "button": "bg:#263746 #e6edf3",
    "button.focused": "bg:#55d6d0 #101820 bold",
})


def _enter_key_compatibility():
    """Map LF (Ctrl+J), sent by some Android keyboards, to Enter."""
    bindings = KeyBindings()

    @bindings.add("c-j")
    def _ctrl_j(event):
        event.app.key_processor.feed(KeyPress(Keys.ControlM, "\r"), first=True)

    return bindings


def _run_dialog(dialog, extra_bindings=None):
    bindings = KeyBindings()

    @bindings.add("escape")
    def _escape(event):
        event.app.exit(result=None)

    merged = [load_key_bindings()]
    if extra_bindings is not None:
        merged.append(extra_bindings)
    merged.append(bindings)

    app = Application(
        layout=Layout(dialog),
        key_bindings=merge_key_bindings(merged),
        mouse_support=True,
        style=_STYLE,
        full_screen=True,
    )
    return app.run()


def select_option(title, text, options, default=None):
    """Select an option with arrows, Enter, touch, or Esc to go back."""
    if not options:
        return None

    radio = RadioList(
        values=list(options),
        default=default if default is not None else options[0][0],
    )

    radio_bindings = KeyBindings()

    @radio_bindings.add("enter")
    @radio_bindings.add("c-j")
    def _select(event):
        event.app.exit(result=radio.current_value)

    @radio_bindings.add("escape")
    def _cancel(event):
        event.app.exit(result=None)

    radio.control.key_bindings = merge_key_bindings(
        [radio.control.key_bindings, radio_bindings]
    )

    dialog = Dialog(
        title=title,
        body=HSplit(
            [Label(text=text, dont_extend_height=True), radio],
            padding=1,
        ),
        buttons=[
            Button(
                text="Select",
                handler=lambda: get_app().exit(result=radio.current_value),
            ),
            Button(
                text="Back",
                handler=lambda: get_app().exit(result=None),
            ),
        ],
        with_background=True,
    )
    return _run_dialog(dialog, _enter_key_compatibility())


def confirm_action(title, text):
    """Confirm an action using Enter, arrow/tab keys, or touch."""
    dialog = Dialog(
        title=title,
        body=Label(text=text),
        buttons=[
            Button(text="Yes", handler=lambda: get_app().exit(result=True)),
            Button(text="No", handler=lambda: get_app().exit(result=False)),
        ],
        with_background=True,
    )
    return _run_dialog(dialog, _enter_key_compatibility()) is True


def show_message(title, text):
    """Show a message and wait for Enter, touch, or Esc."""
    dialog = Dialog(
        title=title,
        body=Label(text=text),
        buttons=[
            Button(text="OK", handler=lambda: get_app().exit(result=True)),
        ],
        with_background=True,
    )
    _run_dialog(dialog, _enter_key_compatibility())
