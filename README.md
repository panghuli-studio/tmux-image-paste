# tmux Image Paste

在 Mac 上复制图片，在 SSH 连接的远端 tmux 中按 **⌘V**，直接把图片交给 Codex、Claude Code 等终端工具。自动上传、填入远端路径，不需要手动保存、运行 scp 或切换窗口。普通文字粘贴保持原样，不会自动按回车。

目前提供源码构建安装，支持 **macOS 客户端 → Linux amd64/arm64 VPS → tmux**。没有发布签名安装包；Windows、Linux 本地客户端尚不支持。

## 使用方式

1. 在浏览器或图片应用中复制图片。截图到剪贴板可按 `⌃⌘⇧4`。
2. 切回终端里已经打开的远端 tmux 窗格。
3. 按 `⌘V`。Codex 等工具会把远端图片路径识别为图片附件；确认内容后自行发送。

普通 shell 会收到图片路径，无法识图的程序不会因此获得识图能力。

支持识别的本地终端：Warp、Terminal.app、iTerm2、Ghostty、Alacritty、kitty、WezTerm。**已实测 Warp；其他终端的应用标识已接入，尚未逐一完成实际按键验证。**

## 安装

本地需要 Python 3.9+、Go 1.25.13+、Git 和 Xcode 命令行工具（包含 Swift 与 Clang）。构建会从 GitHub 获取固定提交的 cc-clip 和 pngpaste，通过 Go 获取其依赖，不执行上游一键安装脚本。

远端需要 Linux、tmux、Python 3，以及可通过 OpenSSH 登录的账号。先在 `~/.ssh/config` 中设置自己的主机别名，例如 `my-vps`，确认 `ssh -o BatchMode=yes my-vps true` 能成功。不接受裸密码，使用现有密钥或 SSH 代理。

```bash
git clone https://github.com/panghuli-studio/tmux-image-paste.git
cd tmux-image-paste
python3 scripts/build.py
python3 scripts/manage.py install --host my-vps
```

安装后，在 **系统设置 → 隐私与安全性 → 辅助功能** 允许 `PasteBridge`。若列表里没有，点击「+」，按 `⌘⇧G`，输入 `~/.local/share/tmux-image-paste/PasteBridge.app`，添加后启用。

随后可继续使用现有 tmux 和代理进程。三个后台服务登录时自动启动；安装文件位于 `~/.local/share/tmux-image-paste/`，不依赖 Git 仓库原来的位置。

### 端口与连接范围

默认本地和远端通道端口均为 `18339`，只监听 `127.0.0.1`。端口被占用时可指定：

```bash
python3 scripts/manage.py install --host my-vps --port 19339 --remote-port 29339
```

当前一台 Mac 配置一个目标 SSH 主机。快捷键助手判断前台终端及剪贴板内容，不判断当前标签页连接的是哪个主机：**请在已配置主机的 tmux 中粘贴图片。**

远端按账号安装，一次由一个 Mac 提供剪贴板。多人或多台 Mac 同账号连接同一 VPS 的路由尚未实现。其他账号有独立 tmux 和安装配置时，应使用不同远端端口。

安装使用默认 tmux 服务，并在 `~/.tmux.conf` 添加一行加载配置。已有根键表的 `Control+V` 自定义绑定时会拒绝安装，不覆盖。独立 tmux socket 需手动加载 `~/.local/share/tmux-image-paste/tmux.conf`。如果已经使用另一条 tmux 配置路径，请先评估并迁移加载行；本版不自动合并这些配置。

## 原理

```mermaid
sequenceDiagram
    participant Mac as Mac 快捷键助手
    participant Tmux as 远端 tmux
    participant Clip as Mac 剪贴板服务
    participant Agent as Codex / Claude Code
    Mac->>Tmux: 图片 ⌘V 转交为 Control+V
    Tmux->>Clip: 经 SSH 通道请求图片
    Clip-->>Tmux: 图片字节
    Tmux->>Tmux: 保存为远端 PNG
    Tmux->>Agent: 用括号粘贴填入图片路径
```

图片传输复用 [cc-clip](https://github.com/ShunmeiCho/cc-clip)，Mac 剪贴板读取复用 [pngpaste](https://github.com/jcsalterego/pngpaste)。本项目实现 Mac 快捷键适配、tmux 窗格路由和安装配置；没有改造代理程序，也不需要图形桌面、Xvfb 或替换 xclip。

剪贴板在图片粘贴请求发生时读取，不持续同步剪贴板历史。服务通过带凭据的回环接口与 SSH 反向通道通信，不使用公共图床。配置的 VPS 账号持有该接口凭据，能在通道开启时请求本地剪贴板数据，因此只连接自己信任的主机和账号。上传图片保留在远端用户运行目录或临时目录，不自动清理；单张图片上限沿用 cc-clip 默认 20 MiB。

## 检查和卸载

```bash
python3 scripts/manage.py doctor
python3 scripts/manage.py uninstall
```

日志：`~/.local/share/tmux-image-paste/{clipboard,tunnel,keys}.log`。卸载会停止后台服务并移除本项目的 tmux 绑定与加载行，保留图片和运行文件；辅助功能权限可在系统设置中移除。

重新构建或升级应用后，macOS 可能要求重新授权辅助功能。SSH 账号、密钥及凭据不包含在源码仓库中。

## 验证与边界

- 在 macOS 27.2.1、Warp、Linux x86_64、tmux 3.6 上，原始部署已完成图片复制 → ⌘V → 远端图片附件的实际操作验证。
- 图片传输前后 SHA-256 一致；独立 SSH 伪终端测试确认粘贴到原 socket、原窗格，不提交消息。
- Codex CLI 0.169.0 已将括号粘贴的远端路径转换为 `[Image #1]`；Claude Code 2.1.339 为验证环境中使用的版本。
- 通用安装器有配置和适配脚本回归测试；未将当前已运行的个人部署直接替换成仓库版。Linux arm64 的二进制可交叉构建，尚无实际 arm64 VPS 端到端验证。
- 仓库版 Linux amd64 二进制与 tmux 适配脚本已在 VPS 隔离目录实测：独立凭据目录鉴权、SSH 取图、填入正确 socket/窗格，图片 SHA-256 一致；测试目录与 tmux 服务已清理。

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q scripts tests
bash -n src/tmux-image-paste
swiftc -warnings-as-errors src/PasteBridge.swift -o /tmp/PasteBridge
```

本项目 MIT 许可。构建依赖的具体版本及许可证见 [THIRD_PARTY.md](THIRD_PARTY.md)。
