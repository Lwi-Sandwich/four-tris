#!/usr/bin/env python3
"""Region screenshot helper for four-tris running under Wine on Linux.

four-tris (the Windows exe) launches this script through Wine's
`start.exe /unix` when the Screenshot button is pressed. It asks the
desktop for an interactive screenshot (on GNOME this opens the normal
drag-to-select screenshot UI), then writes:

    <this dir>/snap/snap.png   the selected region
    <this dir>/snap/status     "ok", "cancel" or "error: ..."

four-tris polls for `status`, so it is always written last, atomically.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.parse import unquote, urlparse

HERE = os.path.dirname(os.path.realpath(__file__))
OUT_DIR = os.path.join(HERE, "snap")
OUT_PNG = os.path.join(OUT_DIR, "snap.png")
OUT_STATUS = os.path.join(OUT_DIR, "status")


def write_status(text):
    fd, tmp = tempfile.mkstemp(dir=OUT_DIR, prefix=".status-")
    with os.fdopen(fd, "w") as f:
        f.write(text + "\n")
    os.replace(tmp, OUT_STATUS)


def portal_screenshot():
    """Interactive screenshot via xdg-desktop-portal.

    Returns a local file path, None if the user cancelled, or raises.
    """
    import gi

    gi.require_version("Gio", "2.0")
    from gi.repository import Gio, GLib

    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    sender = bus.get_unique_name()[1:].replace(".", "_")
    token = "fourtris%d" % os.getpid()
    request_path = "/org/freedesktop/portal/desktop/request/%s/%s" % (sender, token)

    loop = GLib.MainLoop()
    result = {}

    def on_response(_conn, _sender, _path, _iface, _signal, params):
        code, results = params.unpack()
        result["code"] = code
        result["uri"] = results.get("uri")
        loop.quit()

    # Subscribe before calling so the response can't be missed.
    sub = bus.signal_subscribe(
        "org.freedesktop.portal.Desktop",
        "org.freedesktop.portal.Request",
        "Response",
        request_path,
        None,
        Gio.DBusSignalFlags.NONE,
        on_response,
    )
    try:
        options = {
            "handle_token": GLib.Variant("s", token),
            "interactive": GLib.Variant("b", True),
            "modal": GLib.Variant("b", True),
        }
        bus.call_sync(
            "org.freedesktop.portal.Desktop",
            "/org/freedesktop/portal/desktop",
            "org.freedesktop.portal.Screenshot",
            "Screenshot",
            GLib.Variant("(sa{sv})", ("", options)),
            GLib.VariantType("(o)"),
            Gio.DBusCallFlags.NONE,
            -1,
            None,
        )
        loop.run()
    finally:
        bus.signal_unsubscribe(sub)

    if result.get("code") != 0:  # 1 = cancelled, 2 = other failure
        if result.get("code") == 1:
            return None
        raise RuntimeError("portal response %r" % result.get("code"))
    uri = result.get("uri")
    if not uri:
        raise RuntimeError("portal returned no uri")
    return unquote(urlparse(uri).path)


def gnome_screenshot_fallback():
    """Fallback for systems without the screenshot portal."""
    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    os.unlink(tmp)
    subprocess.run(["gnome-screenshot", "-a", "-f", tmp], check=False)
    return tmp if os.path.exists(tmp) and os.path.getsize(tmp) > 0 else None


def discard(path, started):
    """Delete the desktop's saved copy of the screenshot (GNOME saves it to
    ~/Pictures/Screenshots). Only removes a file created by this capture."""
    try:
        if os.path.isfile(path) and os.path.getmtime(path) >= started:
            os.remove(path)
    except OSError:
        pass


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    started = time.time() - 1  # small slack for filesystem timestamp rounding
    try:
        try:
            path = portal_screenshot()
        except Exception as portal_err:
            if shutil.which("gnome-screenshot") is None:
                raise portal_err
            path = gnome_screenshot_fallback()

        if path is None:
            write_status("cancel")
            return 1

        shutil.copyfile(path, OUT_PNG)
        if os.environ.get("FOURTRIS_KEEP_SCREENSHOT") != "1":
            discard(path, started)
        write_status("ok")
        return 0
    except Exception as e:  # always unblock four-tris
        write_status("error: %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
