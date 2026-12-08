#!/usr/bin/env python3
import argparse
import json
import os
import platform
import plistlib
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path.home() / ".local/share/tmux-image-paste"
LABEL = "com.panghuli.tmux-image-paste"
SOURCE_LINE = "source-file ~/.local/share/tmux-image-paste/tmux.conf"


def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def port(value):
    value = int(value)
    if not 1024 <= value <= 65535:
        raise argparse.ArgumentTypeError("端口必须在 1024–65535 之间")
    return value


def host_alias(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value):
        raise argparse.ArgumentTypeError("请使用 ~/.ssh/config 中的主机别名")
    return value


def service_configs(base, config, python):
    common = {
        "RunAtLoad": True,
        "KeepAlive": True,
        "ThrottleInterval": 10,
        "EnvironmentVariables": {"PATH": f"{base}:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"},
    }
    commands = {
        "clipboard": [str(base / "cc-clip"), "serve", "--port", str(config["port"])],
        "tunnel": [python, str(base / "runtime.py")],
        "keys": [str(base / "PasteBridge.app/Contents/MacOS/PasteBridge")],
    }
    result = {}
    for name, args in commands.items():
        env = dict(common["EnvironmentVariables"])
        if name == "clipboard":
            env["HOME"] = str(base / "state/home")
        result[name] = {
            **common,
            "Label": f"{LABEL}.{name}",
            "ProgramArguments": args,
            "EnvironmentVariables": env,
            "StandardOutPath": str(base / f"{name}.log"),
            "StandardErrorPath": str(base / f"{name}.log"),
        }
    return result


def remote_install(remote_port):
    return f"""set -eu
if [ ! -e "$HOME/.tmux.conf" ] && [ -f "${{XDG_CONFIG_HOME:-$HOME/.config}}/tmux/tmux.conf" ]; then
    echo 'Existing XDG tmux configuration is not supported by this installer; nothing was replaced.' >&2
    exit 1
fi
base="$HOME/.local/share/tmux-image-paste"
umask 077
mkdir -p "$base/state/home/.cache/cc-clip"
mv "$base/cc-clip.new" "$base/cc-clip"
chmod 700 "$base/cc-clip" "$base/tmux-image-paste"
printf '%s\\n' {remote_port} > "$base/port"
line='{SOURCE_LINE}'
touch ~/.tmux.conf
if ! grep -Fqx "$line" ~/.tmux.conf; then
    cp -p ~/.tmux.conf "$base/tmux.conf.before"
    printf '\\n%s\\n' "$line" >> ~/.tmux.conf
fi
if tmux list-sessions >/dev/null 2>&1; then
    tmux source-file "$base/tmux.conf"
fi
"""


def stop_services():
    for name in ["keys", "tunnel", "clipboard"]:
        path = Path.home() / f"Library/LaunchAgents/{LABEL}.{name}.plist"
        if path.exists():
            subprocess.run(
                ["launchctl", "bootout", f"gui/{os.getuid()}", str(path)],
                check=False,
                capture_output=True,
            )


def install(args):
    dist = ROOT / "dist"
    if not (dist / "PasteBridge.app").exists():
        raise SystemExit("请先运行 python3 scripts/build.py")
    target = run(
        "ssh",
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=10",
        args.host,
        "uname -s; uname -m; command -v tmux; command -v python3",
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    if len(target) != 4 or target[0] != "Linux" or target[1] not in ["x86_64", "aarch64", "arm64"]:
        raise SystemExit("远端需要 Linux amd64/arm64，并已安装 tmux 和 Python 3")
    binding = run(
        "ssh",
        args.host,
        "tmux list-keys -T root C-v 2>/dev/null || true",
        capture_output=True,
        text=True,
    ).stdout
    if binding and ".local/share/tmux-image-paste/tmux-image-paste" not in binding:
        raise SystemExit("远端已有自定义 Control+V 绑定，请先处理冲突；未覆盖现有绑定")
    arch = "amd64" if target[1] == "x86_64" else "arm64"
    config = {"host": args.host, "port": args.port, "remote_port": args.remote_port or args.port}
    run("ssh", args.host, "umask 077; mkdir -p ~/.local/share/tmux-image-paste")
    for source, name in [
        (dist / f"cc-clip-linux-{arch}", "cc-clip.new"),
        (ROOT / "src/tmux-image-paste", "tmux-image-paste"),
        (ROOT / "src/tmux.conf", "tmux.conf"),
    ]:
        run("scp", str(source), f"{args.host}:.local/share/tmux-image-paste/{name}")
    run("ssh", args.host, "sh -s", input=remote_install(config["remote_port"]), text=True)
    stop_services()
    BASE.mkdir(parents=True, exist_ok=True)
    (BASE / "state/home").mkdir(parents=True, exist_ok=True, mode=0o700)
    for name in ["cc-clip", "pngpaste", "LICENSE.cc-clip", "LICENSE.pngpaste"]:
        shutil.copy2(dist / name, BASE / name)
    shutil.copytree(dist / "PasteBridge.app", BASE / "PasteBridge.app", dirs_exist_ok=True)
    shutil.copy2(ROOT / "scripts/runtime.py", BASE / "runtime.py")
    (BASE / "config.json").write_text(json.dumps(config, indent=2) + "\n")
    agents = Path.home() / "Library/LaunchAgents"
    agents.mkdir(parents=True, exist_ok=True)
    for name, service in service_configs(BASE, config, sys.executable).items():
        path = agents / f"{LABEL}.{name}.plist"
        with path.open("wb") as file:
            plistlib.dump(service, file)
        run("launchctl", "bootstrap", f"gui/{os.getuid()}", str(path))
    print(f"已安装到 {BASE}")
    print("请在系统设置 → 隐私与安全性 → 辅助功能中允许 PasteBridge。")
    print("复制图片，在远端 tmux 中按 ⌘V；普通文字粘贴保持原样。")


def uninstall():
    config = json.loads((BASE / "config.json").read_text())
    script = """set -eu
python3 - <<'PY'
from pathlib import Path
path = Path.home() / '.tmux.conf'
if path.exists():
    line = 'source-file ~/.local/share/tmux-image-paste/tmux.conf'
    path.write_text(''.join(row for row in path.read_text().splitlines(keepends=True) if row.strip() != line))
PY
binding=$(tmux list-keys -T root C-v 2>/dev/null || true)
case "$binding" in
    *'.local/share/tmux-image-paste/tmux-image-paste'*) tmux unbind-key -n C-v ;;
esac
"""
    run("ssh", config["host"], "sh -s", input=script, text=True)
    stop_services()
    for name in ["keys", "tunnel", "clipboard"]:
        (Path.home() / f"Library/LaunchAgents/{LABEL}.{name}.plist").unlink(missing_ok=True)
    print("已卸载后台服务和 tmux 绑定；图片、凭据及源文件保留，可自行删除。")


def doctor():
    config = json.loads((BASE / "config.json").read_text())
    for name in ["clipboard", "tunnel", "keys"]:
        result = run(
            "launchctl",
            "print",
            f"gui/{os.getuid()}/{LABEL}.{name}",
            capture_output=True,
            text=True,
        )
        if "state = running" not in result.stdout:
            raise SystemExit(f"{name} 未运行，请检查 {BASE / (name + '.log')}")
        print(f"{name}: 运行中")
    code = f'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:{config["remote_port"]}/health", timeout=5).read().decode())'
    run("ssh", config["host"], "python3 -c " + shlex.quote(code))


def main():
    parser = argparse.ArgumentParser(description="Mac → SSH → tmux 图片粘贴")
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("install", help="安装到当前 Mac 与指定 Linux VPS")
    setup.add_argument("--host", required=True, type=host_alias, help="SSH 配置中的主机别名")
    setup.add_argument("--port", type=port, default=18339, help="本地剪贴板服务端口")
    setup.add_argument("--remote-port", type=port, help="远端 SSH 通道端口；默认与本地相同")
    commands.add_parser("doctor", help="检查服务与 SSH 通道")
    commands.add_parser("uninstall", help="卸载服务和快捷键；保留上传图片")
    args = parser.parse_args()
    if platform.system() != "Darwin":
        parser.error("本地助手目前支持 macOS；远端支持 Linux")
    if args.command == "install":
        install(args)
    elif args.command == "doctor":
        doctor()
    else:
        uninstall()


if __name__ == "__main__":
    main()
