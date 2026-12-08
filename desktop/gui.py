import platform
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk
import webbrowser
from tkinter import ttk

from desktop.background import control, stop_background
from desktop.core import (
    VERSION,
    check_local_port,
    install_remote,
    launch_background,
    load_config,
    save_config,
    startup,
    validate_config,
)


def main():
    root = tk.Tk()
    root.title("tmux Image Paste")
    root.geometry("600x480")
    root.minsize(460, 440)
    frame = ttk.Frame(root, padding=24)
    frame.pack(fill="both", expand=True)
    ttk.Label(frame, text="把图片粘贴到远端 tmux", font=("TkDefaultFont", 18, "bold")).pack(
        anchor="w", pady=(0, 8)
    )
    ttk.Label(
        frame, text="使用现有 SSH 密钥登录；安装后保留当前终端和代理会话。", wraplength=520
    ).pack(anchor="w", pady=(0, 20))
    try:
        config = load_config()
    except (OSError, ValueError, KeyError):
        config = {"host": "", "ssh_port": 0, "port": 18339, "remote_port": 18339}
    variables = {
        name: tk.StringVar(value=str(value) if value else "") for name, value in config.items()
    }
    fields = ttk.Frame(frame)
    fields.pack(fill="x")
    fields.columnconfigure(1, weight=1)
    labels = [
        ("host", "SSH 主机", "my-vps 或 user@example.com"),
        ("ssh_port", "SSH 端口", "留空时跟随 SSH 配置"),
        ("port", "本地通道端口", "18339"),
        ("remote_port", "远端通道端口", "18339"),
    ]
    entries = []
    for row, (name, label, hint) in enumerate(labels):
        ttk.Label(fields, text=label).grid(
            row=row * 2, column=0, sticky="w", padx=(0, 16), pady=(5, 0)
        )
        entry = ttk.Entry(fields, textvariable=variables[name])
        entry.grid(row=row * 2, column=1, sticky="ew", pady=(5, 0))
        ttk.Label(fields, text=hint).grid(row=row * 2 + 1, column=1, sticky="w", pady=(2, 4))
        entries.append(entry)
    events = queue.Queue()
    message = tk.StringVar(value="")
    ttk.Label(frame, textvariable=message, wraplength=520).pack(anchor="w", fill="x", pady=(16, 10))
    actions = ttk.Frame(frame)
    actions.pack(fill="x")

    def install():
        try:
            value = validate_config({key: variable.get() for key, variable in variables.items()})
        except (ValueError, KeyError) as error:
            message.set(str(error))
            return
        button.configure(state="disabled")

        def work():
            try:
                if platform.system() == "Darwin" and sys.executable.startswith("/Volumes/"):
                    raise RuntimeError("请先把应用拖入“应用程序”，再从那里打开并安装连接。")
                owned_port = load_config()["port"] if control("status").get("running") else None
                check_local_port(value["port"], owned_port)
                install_remote(value, lambda text: events.put(("status", text)))
                startup(False)
                stop_background()
                save_config(value)
                events.put(("status", "正在启用后台服务…"))
                startup(True)
                if platform.system() != "Darwin":
                    launch_background()
                for _ in range(100):
                    state = control("status")
                    if state.get("connected"):
                        break
                    if state.get("phase") == "error":
                        raise RuntimeError(state.get("error", "SSH 通道未能建立。"))
                    time.sleep(0.3)
                else:
                    raise RuntimeError("后台服务尚未连接，请查看日志或检查 SSH 配置。")
                shortcut = (
                    "⌘V"
                    if platform.system() == "Darwin"
                    else "Ctrl+V / Ctrl+Shift+V"
                    if platform.system() == "Windows"
                    else "Ctrl+Shift+V（X11）；前缀键后按 v（Wayland）"
                )
                events.put(
                    (
                        "done",
                        f"安装完成。复制图片，在远端 tmux 中按 {shortcut}。首次使用 Mac 时请授权辅助功能。",
                    )
                )
            except (OSError, RuntimeError, ValueError) as error:
                events.put(("done", str(error)))

        threading.Thread(target=work, daemon=True).start()

    def permissions():
        if platform.system() == "Darwin":
            subprocess.Popen(
                [
                    "open",
                    "x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility",
                ]
            )
        else:
            webbrowser.open("https://github.com/panghuli-studio/tmux-image-paste#使用方式")

    def stop():
        startup(False)
        stop_background()
        message.set("后台服务已停用，已上传图片保留。重新安装可恢复使用。")

    button = ttk.Button(actions, text="连接并安装", command=install)
    button.pack(side="left")
    ttk.Button(
        actions,
        text="授权快捷键" if platform.system() == "Darwin" else "使用说明",
        command=permissions,
    ).pack(side="left", padx=8)
    ttk.Button(actions, text="停用", command=stop).pack(side="right")
    ttk.Label(frame, text=f"v{VERSION} · 登录后自动运行 · 图片不会自动发送给代理").pack(
        anchor="w", side="bottom", pady=(16, 0)
    )

    def poll():
        while not events.empty():
            kind, text = events.get_nowait()
            message.set(text)
            if kind == "done":
                button.configure(state="normal")
        root.after(150, poll)

    poll()
    root.mainloop()
