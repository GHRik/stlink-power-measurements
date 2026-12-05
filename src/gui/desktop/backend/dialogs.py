"""Attention dialogs for hardware steps that require a physical action."""

import os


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
        previous = window.on_top
        try:
            window.on_top = True
            window.restore()
            window.show()
            # JavaScript alert provides a single OK button on other desktop backends.
            import json

            window.evaluate_js(f"alert({json.dumps(heading + chr(10) + chr(10) + explanation)})")
            return True
        finally:
            window.on_top = previous

    import ctypes
    from ctypes import wintypes
    import winsound
    from System import Action
    from System.Windows.Forms import FormWindowState

    accepted = False

    def show():
        nonlocal accepted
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
                "HIL — disconnect USB hub",
                heading,
                explanation,
                0x0001,
                # MAKEINTRESOURCEW(-1) is TD_WARNING_ICON. Keep it
                # as a 16-bit resource ID, not an all-bits-set pointer.
                ctypes.c_void_p(0xFFFF),
                ctypes.byref(button),
            )
            if result < 0:
                raise OSError(f"TaskDialog failed: {result}")
            accepted = button.value == 1
        finally:
            owner.TopMost = previous

    window.native.Invoke(Action(show))
    return accepted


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
            import json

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
