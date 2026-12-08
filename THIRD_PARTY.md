# 第三方组件

本项目不把运行凭据、日志或预编译二进制提交到仓库。构建脚本获取以下固定源码提交，编译时将其许可证复制到产物目录和本地安装目录。

| 组件 | 源码提交 | 许可证 | 用途 |
| --- | --- | --- | --- |
| [cc-clip](https://github.com/ShunmeiCho/cc-clip) | `c7e25a177ca1b59169e26aef9e2a90b80b15a86b`，v0.13.1 后的修复提交 | MIT，见 [LICENSE.cc-clip](LICENSE.cc-clip) | 读取剪贴板与图片传输 |
| [pngpaste](https://github.com/jcsalterego/pngpaste) | `67c39829fedb97397b691617f10a68af75cf0867`，0.2.3 | BSD 2-Clause，见 [LICENSE.pngpaste](LICENSE.pngpaste) | 从 macOS 剪贴板提取 PNG |

cc-clip 的 Go 依赖由其 `go.mod` / `go.sum` 固定。发布构建产物时应一并保留依赖的许可证。

桌面发行包还包含 Python、Tcl/Tk，以及 PyInstaller 的启动程序；Linux 包包含 python-xlib。许可证分别保存在 `LICENSE.Python`、`LICENSE.Tcl`、`LICENSE.Tk`、`LICENSE.PyInstaller` 和 `LICENSE.python-xlib`，构建时复制进安装包。

PyInstaller 采用 GPL 并附有允许分发非 GPL 应用的启动程序例外。python-xlib 为 LGPL，未在本项目中修改；其源码可从 [python-xlib 上游](https://github.com/python-xlib/python-xlib/tree/0.33) 获取。需要替换该库时，可以修改构建环境中的 python-xlib 并用公开的 `scripts/package.py` 重新构建；本项目不限制为调试库修改而进行的逆向分析。

桌面组件版本固定在 `pyproject.toml` 与 `poetry.lock`。发布流程中的 Python 来自各系统官方发行构建，发行说明记录所用版本；原始源码构建不要求使用者安装这些开发依赖。
