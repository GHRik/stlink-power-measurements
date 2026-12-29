"""Attention dialogs for hardware steps that require a physical action."""

import json
import os
import threading


def _page_disconnect_hub_dialog(window, message):
    """Show the prompt in the page and block until the user answers it."""
    script = """
        new Promise(resolve => {
            const dialog = document.createElement('dialog');
            const form = document.createElement('form');
            form.method = 'dialog';
            const text = document.createElement('p');
            text.style.whiteSpace = 'pre-line';
            text.textContent = MESSAGE;
            const label = document.createElement('label');
            const checkbox = document.createElement('input');
            checkbox.type = 'checkbox';
            label.append(checkbox, document.createTextNode(' I have ground isolation. Dont remind me more in this gui run.'));
            const button = document.createElement('button');
            button.value = 'ok'; button.textContent = 'OK';
            form.append(text, label, document.createElement('p'), button);
            // Like the Windows prompt, only OK answers it; Escape does not dismiss it.
            dialog.addEventListener('cancel', event => event.preventDefault());
            dialog.addEventListener('close', () => {
                resolve({accepted: dialog.returnValue === 'ok', dontRemind: checkbox.checked});
                dialog.remove();
            });
            dialog.append(form); document.body.append(dialog); dialog.showModal();
        })
    """.replace("MESSAGE", json.dumps(message))
    answer = {}
    answered = threading.Event()

    def receive(result):
        if isinstance(result, dict):
            answer.update(result)
        answered.set()

    previous = window.on_top
    try:
        window.on_top = True
        window.restore()
        window.show()
        # evaluate_js() returns before a promise settles; the callback delivers its value.
        window.evaluate_js(script, receive)
        while not answered.wait(0.2):
            if window.events.closed.is_set():
                return False, False
        accepted = bool(answer.get("accepted"))
        return accepted, accepted and bool(answer.get("dontRemind"))
    finally:
        window.on_top = previous


def disconnect_hub_dialog(window):
    heading = "Disconnect the DUT USB hub from the PC"
    explanation = (
        "Prevent USB connections from affecting the measurements.\n\n"
        "A connected hub can change current readings even when its ports are OFF.\n\n"
        "Keep STLINK and the relay controller connected.\n"
        "Disconnect the DUT hub for measurements without this USB influence.\n\n"
        "Click OK to continue. You may leave the hub connected if this is intentional."
    )
    if os.name != "nt":
        return _page_disconnect_hub_dialog(window, heading + "\n\n" + explanation)

    import ctypes
    from ctypes import wintypes
    import winsound
    from System import Action
    from System.Windows.Forms import FormWindowState

    accepted = False
    dont_remind = False

    def show():
        nonlocal accepted, dont_remind
        owner = window.native
        previous = owner.TopMost
        try:
            if owner.WindowState == FormWindowState.Minimized:
                owner.WindowState = FormWindowState.Normal
            owner.TopMost = True
            owner.Show()
            owner.BringToFront()
            owner.Activate()
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            dialog = ctypes.WinDLL("comctl32").TaskDialogIndirect

            class TASKDIALOGCONFIG(ctypes.Structure):
                _fields_ = [
                    ("cbSize", wintypes.UINT),
                    ("hwndParent", wintypes.HWND),
                    ("hInstance", wintypes.HINSTANCE),
                    ("dwFlags", wintypes.UINT),
                    ("dwCommonButtons", wintypes.UINT),
                    ("pszWindowTitle", wintypes.LPCWSTR),
                    ("pszMainIcon", ctypes.c_void_p),
                    ("pszMainInstruction", wintypes.LPCWSTR),
                    ("pszContent", wintypes.LPCWSTR),
                    ("cButtons", wintypes.UINT),
                    ("pButtons", ctypes.c_void_p),
                    ("nDefaultButton", ctypes.c_int),
                    ("cRadioButtons", wintypes.UINT),
                    ("pRadioButtons", ctypes.c_void_p),
                    ("nDefaultRadioButton", ctypes.c_int),
                    ("pszVerificationText", wintypes.LPCWSTR),
                    ("pszExpandedInformation", wintypes.LPCWSTR),
                    ("pszExpandedControlText", wintypes.LPCWSTR),
                    ("pszCollapsedControlText", wintypes.LPCWSTR),
                    ("pszFooterIcon", ctypes.c_void_p),
                    ("pszFooter", wintypes.LPCWSTR),
                    ("pfCallback", ctypes.c_void_p),
                    ("lpCallbackData", ctypes.c_ssize_t),
                    ("cxWidth", wintypes.UINT),
                ]

            button, verification = ctypes.c_int(), ctypes.c_int()
            config = TASKDIALOGCONFIG()
            config.cbSize = ctypes.sizeof(config)
            config.hwndParent = owner.Handle.ToInt64()
            config.dwCommonButtons = 0x0001
            config.pszWindowTitle = "HIL — disconnect USB hub"
            config.pszMainIcon = ctypes.c_void_p(0xFFFF)
            config.pszMainInstruction = heading
            config.pszContent = explanation
            config.pszVerificationText = (
                "I have ground isolation. Dont remind me more in this gui run."
            )
            result = dialog(
                ctypes.byref(config), ctypes.byref(button), None, ctypes.byref(verification)
            )
            if result < 0:
                raise OSError(f"TaskDialog failed: {result}")
            accepted = button.value == 1
            dont_remind = bool(verification.value)
        finally:
            owner.TopMost = previous

    window.native.Invoke(Action(show))
    return accepted, dont_remind


def measurements_completed_dialog(window, demo=False):
    heading = "Demo completed" if demo else "Measurements completed"
    explanation = (
        "Synthetic demo results are available below."
        if demo
        else "All measurements have finished. Results are available below."
    )
    message = f"{heading}\n\n{explanation}"

    if os.name != "nt":
        previous = window.on_top
        try:
            window.on_top = True
            window.restore()
            window.show()
            window.evaluate_js(f"alert({json.dumps(message)})")
        finally:
            window.on_top = previous
        return True

    import ctypes
    from ctypes import wintypes
    import winsound
    from System import Action
    from System.Windows.Forms import FormWindowState

    def show():
        owner = window.native
        previous = owner.TopMost
        try:
            if owner.WindowState == FormWindowState.Minimized:
                owner.WindowState = FormWindowState.Normal
            owner.TopMost = True
            owner.Show()
            owner.BringToFront()
            owner.Activate()
            winsound.MessageBeep(winsound.MB_OK)
            dialog = ctypes.WinDLL("comctl32").TaskDialog
            dialog.argtypes = [
                wintypes.HWND,
                wintypes.HINSTANCE,
                wintypes.LPCWSTR,
                wintypes.LPCWSTR,
                wintypes.LPCWSTR,
                wintypes.UINT,
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_int),
            ]
            dialog.restype = ctypes.c_long
            button = ctypes.c_int()
            result = dialog(
                owner.Handle.ToInt64(),
                None,
                "STLINK power measurements",
                heading,
                explanation,
                0x0001,
                ctypes.c_void_p(0xFFFD),
                ctypes.byref(button),
            )
            if result < 0:
                raise OSError(f"TaskDialog failed: {result}")
        finally:
            owner.TopMost = previous

    window.native.Invoke(Action(show))
    return True
