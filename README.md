# 投喂猫 · Feed Cat

一套适用于 Windows、macOS 和 Linux 的像素动态光标。18 种状态各有自己的姿势和四帧动画，提供 32、48、64、96 px 四档尺寸。

## 推荐安装方式 · 交给 Agent

**把本项目链接交给 Codex、Claude Code 或其他能操作你当前电脑的 Agent，让它直接安装并启用主题。** Agent 可以识别你的操作系统，从 Releases 获取安装包，并检查安装后的主题状态。

复制下面这句话即可：

```text
请帮我在这台电脑上安装并启用「投喂猫」光标。请检查系统版本，选择合适的安装方式，并在完成后确认主题已生效。
https://github.com/u7663394/feed-cat-cursors
```

**Recommended installation:** Give this repository URL to Codex, Claude Code, or a local agent and ask it to install and apply Feed Cat on this computer.

[下载安装包](https://github.com/u7663394/feed-cat-cursors/releases/latest) · [手动安装与恢复](src/README.md)

![投喂猫的 18 种像素动态光标](preview.gif)

## 离线试玩

在解压后的安装包里打开 `preview.html`。可以切换光标状态、大小和背景，再用试验区的按钮核对点击位置。

## 从源码构建

构建需要 Python 3.9 或更新版本、Pillow、X.Org 的 `xcursorgen`，以及 GIF 标题所用的中文字体。macOS 可使用系统自带的 Hiragino Sans GB。Linux 可使用 Noto Sans CJK 和 DejaVu Sans。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Pillow==11.3.0
python src/build.py
```

构建会生成预览 GIF、离线试玩页和包含三平台光标的 ZIP。可编辑的像素素材和构建脚本位于 `src/`。

## 许可证

项目代码和项目内的光标素材以 [MIT License](LICENSE) 开源。
