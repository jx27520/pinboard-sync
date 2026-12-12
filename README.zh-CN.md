# Pinboard Sync

[English](README.md) | 简体中文

**复制一个 Pinterest 图板链接，将灵感收藏到本地。**

Pinboard Sync 是一个轻量级、以本地存储为主的 Bash / Python 命令行工具，基于 [gallery-dl](https://github.com/mikf/gallery-dl)，用于下载 Pinterest 图板（Board）的图片，并在需要时增量同步新增收藏。适合制作年度愿景板（Vision Board）、穿搭灵感、家居设计参考和旅行灵感库。

主要面向 macOS；Linux 可能可用，但尚未测试。无需 API Key、云端账号或常驻后台服务。

## 功能特点

- 输入完整图板链接，批量保存可访问的图片。
- 按用户和图板自动创建本地目录；不同图板的下载记录相互独立。
- 重复运行时跳过已记录的收藏项目，仅下载未归档的图片。
- 不主动缩放或重新编码图片，尽量保留上游提供的画质。
- 包含图板分区中的图片，过滤视频和非图片扩展名。
- 默认不读取浏览器登录状态；可显式启用 Chrome 登录授权。
- 支持 Python 虚拟环境或 Homebrew 安装方式，不修改或删除 Pinterest 收藏，也不主动删除本地图片。

## 快速开始

### 1. 获取项目

打开 [GitHub 仓库](https://github.com/jx27520/pinboard-sync)，点击 **Code → Download ZIP**，解压后在终端进入项目目录。也可以使用 Git：

```bash
git clone https://github.com/jx27520/pinboard-sync.git
cd pinboard-sync
```

如果终端连接 GitHub 超时，可以改用浏览器下载 ZIP。Mac 用户可以在终端输入 `cd `（末尾保留空格），将解压后的文件夹拖进终端，再按回车。

### 2. 选择安装方式（二选一）

#### 方式 A：Python（默认，无需 Homebrew）

需要 Python 3.10 或更新版本（含 venv、pip）、Bash 和网络连接。

```bash
python3 --version
bash pinboard.sh
```

首次运行会在项目目录创建独立的 `.venv`，并从 PyPI 安装指定版本的 gallery-dl，不需要修改系统 Python 环境。没有 Python 时，可前往 [Python 官网](https://www.python.org/downloads/) 安装。

#### 方式 B：Homebrew（macOS）

已安装 [Homebrew](https://brew.sh/) 的用户可以直接安装上游下载工具：

```bash
brew install gallery-dl
python3 --version
```

若没有 Python 3.10+，再执行 `brew install python`。然后在项目目录运行：

```bash
bash pinboard.sh --brew
```

`--brew` 会使用 PATH 上的 gallery-dl，而不是创建项目虚拟环境或通过 pip 安装依赖。两种方式共享同样的默认下载目录和记录。Homebrew 安装的是 gallery-dl，并非 Pinboard Sync 本身。Homebrew 版本可能与默认固定版本不同，实际兼容性需验证；更新可使用 `brew upgrade gallery-dl`。参见 [官方 Formula](https://formulae.brew.sh/formula/gallery-dl)。

### 3. 复制 Pinterest 图板链接

打开有权访问的 Pinterest 图板，建议先测试公开图板。复制完整链接，例如：

```text
https://www.pinterest.com/exampleuser/design-inspiration/
```

运行脚本后，在 `Paste Pinterest Board URL:` 提示处粘贴链接并按回车。也可以直接传入链接：

```bash
bash pinboard.sh 'https://www.pinterest.com/exampleuser/design-inspiration/'
# Homebrew 方式：
bash pinboard.sh --brew 'https://www.pinterest.com/exampleuser/design-inspiration/'
```

本版本不支持 `pin.it` 短链接、地区域名、个人主页、单个 Pin 或单独的分区链接。请在浏览器打开后复制完整的 `www.pinterest.com/用户名/图板名/` 链接。

## 图片保存在哪里？

默认保存至桌面：

```text
~/Desktop/Pinterest Boards/
└── exampleuser/
    └── design-inspiration/
        ├── ... 图片文件 ...
        └── .pinboard-archive.sqlite3
```

## 如何同步新增图片？

继续在 Pinterest 收藏图片，需要更新本地收藏时，再运行原来的命令即可。无需重新安装工具，也无需保持 Pinterest 网页或终端一直打开。

请保留 `.pinboard-archive.sqlite3`：它记录已成功归档的下载项目。删除本地图片不会自动清除记录。去重基于下载标识，而不是图片内容或视觉相似度；不同 Pin 中的相同图片仍可能重复出现。本工具默认按需运行，不提供定时后台同步。

## 遇到登录验证怎么办？

公开图板也可能要求登录。如果出现 `NotFoundError`，先核对链接，并确认 Chrome 能正常打开该图板。必要时显式启用本机 Chrome 的 Pinterest 登录状态：

```bash
bash pinboard.sh --chrome 'https://www.pinterest.com/exampleuser/design-inspiration/'
# Homebrew 方式：
bash pinboard.sh --brew --chrome 'https://www.pinterest.com/exampleuser/design-inspiration/'
```

该选项将读取登录状态的工作交给 gallery-dl，并指定 Pinterest 域名。macOS 可能弹出钥匙串权限提示；请确认请求来源后再决定是否授权。无需向项目提供密码或导出 Cookie，切勿分享或提交浏览器凭证。仅使用自己的合法授权会话；私密图板无需为了下载而改成公开。登录可能过期，平台拒绝访问时请停止，不要尝试绕过限制。

## 高级用法

```bash
bash pinboard.sh --help
bash pinboard.sh --output "$HOME/Desktop/My Board" 'https://www.pinterest.com/exampleuser/design-inspiration/'
```

如果希望沿用以前的下载目录和记录，可同时指定 `--output` 与 `--archive`：

```bash
bash pinboard.sh --output "$HOME/Desktop/My Board" --archive "$HOME/.my-board.sqlite3" 'https://www.pinterest.com/exampleuser/design-inspiration/'
```

各图板应使用独立记录。图板改名或链接变化后，若希望继续使用原来的历史记录，请显式指定原目录和 archive 文件。

## 测试与已知限制

```bash
python3 -m unittest discover -v
bash -n pinboard.sh
```

如果测试文件位于 `tests/`，使用 `python3 -m unittest discover -s tests -v`。单元测试使用模拟下载器，不连接 Pinterest。默认 PyPI 路线固定 gallery-dl 1.32.22，Homebrew 路线使用 PATH 上的版本。真实下载、macOS 权限、图板访问和版本兼容性需要在实际机器上验证。成功退出不代表所有图片均可获取；Pinterest 可能更改接口或限制访问，图片画质取决于上游提供的文件。

## 使用规范

仅下载你拥有或获得许可保存的内容。公开可见不等于可自由复制或再发布；请尊重 Pinterest 的使用条款、创作者版权、隐私与访问限制。本项目是独立工具，与 Pinterest 官方无关联。请勿将下载的第三方图片、私人凭证或浏览器数据提交到仓库。

## 致谢与许可证

下载引擎：[gallery-dl](https://github.com/mikf/gallery-dl)，适用其自身的 GPL-2.0 许可证。本仓库仅包含独立封装脚本，不分发上游源码或二进制文件。Pinboard Sync 封装代码采用 MIT 许可证，参见 [LICENSE](LICENSE)。
