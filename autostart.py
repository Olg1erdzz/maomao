#!/usr/bin/python3
"""Install or remove the current user's XDG desktop autostart entry."""
import argparse
from pathlib import Path

from gi.repository import GLib


def main():
    parser = argparse.ArgumentParser(description="毛毛打字桌宠登录自启")
    parser.add_argument("action", choices=("enable", "disable"))
    args = parser.parse_args()
    target = (
        Path(GLib.get_user_config_dir())
        / "autostart"
        / "local.maomao.TypingPet.desktop"
    )
    if args.action == "disable":
        target.unlink(missing_ok=True)
        print("已关闭登录自启")
        return

    root = Path(__file__).resolve().parent
    script = str(root / "maomao.py")
    # Desktop Exec uses double quotes and expands percent field codes.
    for char in ("\\", '"', "$", "`"):
        script = script.replace(char, "\\" + char)
    script = script.replace("%", "%%")
    entry = GLib.KeyFile()
    for key, value in {
        "Type": "Application",
        "Name": "毛毛打字桌宠",
        "Exec": f'/usr/bin/python3 "{script}"',
        "Icon": str(root / "maomao.png"),
        "Terminal": "false",
        "X-GNOME-Autostart-enabled": "true",
    }.items():
        entry.set_string("Desktop Entry", key, value)
    target.parent.mkdir(parents=True, exist_ok=True)
    entry.save_to_file(str(target))
    print(f"已启用登录自启，配置文件位于 {target}")


if __name__ == "__main__":
    main()
