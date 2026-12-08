# 第三方组件

本项目不把运行凭据、日志或预编译二进制提交到仓库。构建脚本获取以下固定源码提交，编译时将其许可证复制到产物目录和本地安装目录。

| 组件 | 源码提交 | 许可证 | 用途 |
| --- | --- | --- | --- |
| [cc-clip](https://github.com/ShunmeiCho/cc-clip) | `c7e25a177ca1b59169e26aef9e2a90b80b15a86b`，v0.13.1 后的修复提交 | MIT，见 [LICENSE.cc-clip](LICENSE.cc-clip) | 读取剪贴板与图片传输 |
| [pngpaste](https://github.com/jcsalterego/pngpaste) | `67c39829fedb97397b691617f10a68af75cf0867`，0.2.3 | BSD 2-Clause，见 [LICENSE.pngpaste](LICENSE.pngpaste) | 从 macOS 剪贴板提取 PNG |

cc-clip 的 Go 依赖由其 `go.mod` / `go.sum` 固定。发布构建产物时应一并保留依赖的许可证。
