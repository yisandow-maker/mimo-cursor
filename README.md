# Mimo · 猫咪指针

一只会沿着鼠标轨迹小跑的桌面猫。急停时，它顺着刚才的路线追上来，慢慢收步，停在逗猫棒旁边。

**Windows 10 / 11** · **macOS 12+ 实验版** · **离线网页试玩**

![黑猫、橘猫和布偶沿鼠标轨迹追赶逗猫棒](docs/chase.gif)

## 试试这几个动作

- 移动鼠标画一个直角，再突然停下。Windows 版的小猫会跟着拐弯，托盘菜单里可以调节跟随距离。
- 在输入框里停一会儿，小猫会伸爪去够 I 形指针。选中文字时它会让开。
- 换成布偶，静置 30 秒。它有时会钻进纸箱，有时会翻身晒肚皮。想马上看，可以从托盘菜单选择「试试动作」。

| 扒拉指针 | 钻纸箱和晒肚皮 |
| --- | --- |
| ![伸爪碰文字指针](docs/paw.gif) | ![布偶的两种待机动作](docs/rest.gif) |

## Windows

需要 64 位 Windows、Python 3.12、.NET Framework 4.x 自带的 C# 编译器，以及微软雅黑和 Segoe UI 字体。先在仓库根目录打开 PowerShell。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

构建会从绘图代码生成三只猫的动画、四套系统指针和两个可以单独使用的文件。

| 文件 | 用法 |
| --- | --- |
| `result/Mimo-Ragdoll-v9.html` | 双击用浏览器试玩，不更改系统指针 |
| `result/Mimo-Ragdoll-v9.exe` | 双击启动桌面版。双击托盘猫咪换猫，右键打开设置 |

默认使用动态逗猫棒，左上角的金色圆珠是点击位置。可以选择「保留原箭头」或「减少动作」。启动前请先保存自定义的系统指针方案。正常退出 Mimo 会恢复系统方案。若单独添加并应用了系统指针主题，请到鼠标属性的「指针」页切换回来。

要同时运行隐藏窗口自检和网页逻辑测试，请先安装 Node.js 18 或更高版本，再执行 `.\.venv\Scripts\python.exe build.py --test`。自检不会接管桌面指针。

## macOS

Mac 版使用系统原指针，提供黑猫和橘猫，跟随动作与 Windows 版有差异。需要 Xcode 命令行工具。在仓库根目录运行以下命令。

```sh
zsh mac/Build.command
```

脚本先测试动作控制器，再将应用生成到 `build/` 的独立子目录中，并打印路径。应用仅在本地临时签名，未经 Apple 公证。尚未完成 Mac 真机验证。可选的 [Mousecape 主题](mac/Resources/Mimo.cape) 需另行导入和还原。

## 数据与源码

应用在本机处理鼠标位置、按键、滚轮和指针类型。Windows 版会读取系统输出音量的变化来触发喵叫气泡。它不录音，不保存鼠标轨迹，也不联网。

- [Windows 桌面程序](windows/desktop/) 包含轨迹跟随、系统指针、文本互动和待机逻辑。
- [绘图和动画](windows/art/) 使用 Python 与 Pillow 生成逐帧素材。
- [网页试玩](windows/web/) 包含离线模板和模拟交互测试。
- [Mac 版](mac/) 包含 AppKit 源码、动作测试和本地构建所需的图集。
