<!-- studio-header:start -->
<div align="center">

<a href="https://github.com/panghuli-studio"><img src="https://avatars.githubusercontent.com/u/314172019?v=4" alt="tmux Image Paste" width="88" height="88"></a>

# tmux Image Paste

**复制本机图片，直接粘贴到 SSH 远端 tmux 中的 Codex、Claude Code 等终端工具。**

<a href="https://github.com/panghuli-studio/tmux-image-paste/releases/latest">下载</a> · <a href="#安装与使用">安装与使用</a> · <a href="#原理">原理</a> · <a href="#开发与发行">开发与发行</a> · <a href="#支持项目">支持项目</a>

<a href="https://github.com/panghuli-studio/tmux-image-paste/releases/latest"><img src="https://img.shields.io/github/v/release/panghuli-studio/tmux-image-paste?style=flat-square" alt="GitHub Release"></a>
<a href="LICENSE"><img src="https://img.shields.io/github/license/panghuli-studio/tmux-image-paste?style=flat-square" alt="MIT License"></a>

</div>
<!-- studio-header:end -->

把剪贴板中的图片粘贴到 SSH 远端的 tmux，交给 Codex、Claude Code 等终端工具。提供 macOS、Windows 和 Linux 桌面安装包，内置运行环境，不需要自己编译，也不需要安装 Python、Go 或 Xcode。

**[下载安装包 → GitHub Releases](https://github.com/panghuli-studio/tmux-image-paste/releases)**

| 客户端 | 下载文件 | 图片粘贴 |
| --- | --- | --- |
| macOS 13+，Apple 芯片 | [macos-arm64.dmg](https://github.com/panghuli-studio/tmux-image-paste/releases/download/v0.1.1/tmux-image-paste-0.1.1-macos-arm64.dmg) | `⌘V` |
| macOS 13+，Intel | [macos-amd64.dmg](https://github.com/panghuli-studio/tmux-image-paste/releases/download/v0.1.1/tmux-image-paste-0.1.1-macos-amd64.dmg) | `⌘V` |
| Windows 10/11，x64 | [windows-amd64-setup.exe](https://github.com/panghuli-studio/tmux-image-paste/releases/download/v0.1.1/tmux-image-paste-0.1.1-windows-amd64-setup.exe) | `Ctrl+V` 或 `Ctrl+Shift+V` |
| Ubuntu 22.04+，x64 | [linux-amd64.deb](https://github.com/panghuli-studio/tmux-image-paste/releases/download/v0.1.1/tmux-image-paste-0.1.1-linux-amd64.deb) | X11：`Ctrl+Shift+V`；Wayland：tmux 前缀键后按 `v` |

所有平台也可以在 tmux 中直接按 `F12`。普通文字的粘贴方式保持原样，图片不会自动发送给代理。Linux Wayland 不拦截全局粘贴快捷键；它仍能通过 tmux 内的按键读取图片。

## 安装与使用

1. 下载对应安装包。Mac 打开 `.dmg`，将应用拖入“应用程序”，Windows 运行安装器，Ubuntu 用软件安装器打开 `.deb`。便携压缩包需要解压后保留整个文件夹。
2. 打开 **tmux Image Paste**，填写 SSH 别名（如 `my-vps`）或 `user@example.com`，点击“连接并安装”。SSH 端口留空时沿用现有 SSH 配置。
3. Mac 首次使用时，点击“打开权限设置”，在系统列表中允许 **tmux Image Paste Keys**。系统版本不同，页面可能名为“辅助功能”或“设备控制和数据访问”。关闭设置窗口后后台服务仍会运行，登录时自动启动。
4. 复制图片，切到已配置主机上的 tmux 窗格，使用上表快捷键。截图到 Mac 剪贴板可按 `⌃⌘⇧4`。

使用现有 OpenSSH 密钥或 SSH 代理登录，不保存服务器密码。请先确保同一账号的普通 SSH 连接可用；首次主机密钥信任、密钥口令或账号授权仍需本人完成。Windows 需要启用系统 OpenSSH 客户端。

远端需要 Linux x86_64/arm64、Bash 和 tmux，不需要 Python、图形桌面或编译工具。安装器自动选择并上传相应架构的程序，不需要管理员权限。普通 shell 只收到图片路径；识图能力由 Codex、Claude Code 等工具提供。

## 连接范围与权限

当前一台客户端配置一个 SSH 目标，按远端账号安装。快捷键助手识别前台终端和图片剪贴板，不识别标签页属于哪个 SSH 主机；请在已配置主机的 tmux 中使用图片粘贴。多客户端共用同一远端账号的独立路由尚未实现。

通道默认在两端 `127.0.0.1:18339` 监听，通过 SSH 反向转发，不使用公共图床。界面中可以调整本地与远端通道端口；它们与 SSH 登录端口是不同设置。旧版本已占用端口时，请先停用旧版或换端口。

剪贴板按图片粘贴请求读取，不持续同步历史。配置的远端账号持有访问凭据，能在通道开启时请求本机剪贴板数据，因此只连接自己信任的主机。单张图片默认上限为 20 MiB，上传文件保留在远端用户运行目录或临时目录，不自动清理。

远端新增 `~/.local/share/tmux-image-paste/`，并在当前默认 tmux 配置添加一行加载配置，原配置先备份。保留其他设置；F12 已有自定义绑定时拒绝覆盖。独立 tmux socket 可手动加载其中的 `tmux.conf`。

终端识别规则已包含 Warp、Terminal.app、iTerm2、Ghostty、Alacritty、kitty、WezTerm，以及 Windows Terminal、Tabby、Hyper 等。适配列表不代表每个组合都已人工实测；已验证范围见下文。Windows 使用普通权限的终端，管理员终端受系统输入权限隔离限制。

## 停用、日志和卸载

设置窗口的“停用”会关闭后台服务和登录启动，保留图片及配置。删除或卸载应用前请先停用。

- Mac / Linux：运行配置和日志位于 `~/.local/share/tmux-image-paste/`；Linux 尊重 `XDG_DATA_HOME`。
- Windows：位于 `%LOCALAPPDATA%\tmux-image-paste\`。
- 日志文件为 `background.log`。SSH 断线会自动重建通道，安装阶段会验证通道已连到剪贴板服务。

Mac 的发行流程包含 Developer ID 签名与 Apple 公证，具体结果以 Release 说明为准。Windows 安装器目前没有 Authenticode 证书，系统可能提示未知发布者。

## 原理

```mermaid
sequenceDiagram
    participant Local as 本地快捷键助手
    participant Tmux as 远端 tmux
    participant Clip as 本地剪贴板服务
    participant Agent as Codex / Claude Code
    Local->>Tmux: 图片粘贴转换为 tmux 图片键
    Tmux->>Clip: 通过 SSH 请求图片
    Clip-->>Tmux: 图片字节
    Tmux->>Tmux: 保存为远端 PNG
    Tmux->>Agent: 用括号粘贴填入路径
```

图片传输复用 [cc-clip](https://github.com/ShunmeiCho/cc-clip)，Mac 图片提取复用 [pngpaste](https://github.com/jcsalterego/pngpaste)。桌面界面使用标准 Tk/ttk 控件，PyInstaller 将运行环境一起打包。Windows 使用系统键盘接口，Linux X11 使用 python-xlib；不修改代理程序，不需要 Xvfb 或替换远端 xclip。

## 开发与发行

工作室的集中发布任务定期检查 `main` 上已合并的变更，由 Release Please 更新升版 PR。核对 `pyproject.toml` 和 `desktop/core.py` 的版本后合并提案。获准发行后，从合并提交手动运行 `Package`，完成下方签名与公证步骤。上传并验证各平台安装包后，再更新本页下载链接和签名示例。

以下命令仅面向开发者。使用者直接下载 Release。

```bash
poetry sync --with dev,package
poetry run python scripts/package.py
```

开发依赖由 Poetry 2.5.2 和 `poetry.lock` 管理；运行 `poetry check --lock` 检查锁文件，`poetry run python -m unittest discover -s tests -v` 运行测试。

构建机需要 Python 3.10–3.14（含 Tk）、Go 1.25.13+ 和 Git；Mac 还需要 Xcode 命令行工具，Windows 需要 NSIS，Linux `.deb` 使用 `dpkg-deb`。依赖源码固定到已验证提交。`Package` 工作流在各系统原生环境中构建和检查，安装包输出到 `dist/release/`。

Mac 在本机使用自己的证书和公证钥匙串配置签名，不把私钥传给 GitHub。构建生成的 ZIP 仅用于传递待签名应用；最终 Release 的两个 Mac 架构均只发布签名、公证后的 DMG，不发布 Mac ZIP：

```bash
poetry run python scripts/sign_macos.py dist/release/tmux-image-paste-0.1.1-macos-arm64.zip \
  --identity 'Developer ID Application: YOUR NAME (TEAMID)' \
  --keychain-profile YOUR_NOTARY_PROFILE
```

## 验证与边界

- 原始 Mac → Warp → SSH → tmux → 代理链路已实际出现图片附件；远端图片 SHA-256 与本地一致。
- 源码有配置、端口、SSH 参数、tmux 窗格与普通文字粘贴的回归测试。
- 冻结程序会自检内置组件；Mac 检查 F12 按键事件，Windows 检查系统监听能否注册。
- Linux 在 Xvfb 虚拟 X11 桌面中检查图片粘贴与文字透传；这不等同于实体 Linux 桌面和 Wayland 的完整人工验收。
- 目前没有完成 Windows 实体桌面、每种终端和所有系统版本的人工验收。远端 arm64 程序完成交叉构建，尚无实际 arm64 VPS 端到端验证。

公证上传后若连接中断，可在同一签名命令末尾加 `--resume`，继续已保存的提交编号，避免重复上传。

项目源码为 MIT；打包依赖及其许可证见 [THIRD_PARTY.md](THIRD_PARTY.md)。

## 支持项目

<!-- studio-support:start -->
<div align="center">

<a href="https://github.com/sponsors/panghuli-studio"><img src="https://img.shields.io/badge/GitHub-Sponsors-30363d?style=for-the-badge&amp;logo=githubsponsors&amp;logoColor=EA4AAA" alt="GitHub Sponsors" height="28"></a>
<a href="https://paypal.me/phenix3443"><img src="https://img.shields.io/badge/PayPal-00457C?style=for-the-badge&amp;logo=paypal&amp;logoColor=white" alt="PayPal" height="28"></a>
<a href="https://panghuli-studio.github.io/.github/sponsor/?open=wechat"><img src="https://img.shields.io/badge/WeChat-07C160?style=for-the-badge&amp;logo=wechat&amp;logoColor=white" alt="WeChat Pay" height="28"></a>
<a href="https://panghuli-studio.github.io/.github/sponsor/?open=alipay"><img src="https://img.shields.io/badge/Alipay-1677FF?style=for-the-badge&amp;logo=alipay&amp;logoColor=white" alt="Alipay" height="28"></a>

</div>
<!-- studio-support:end -->
