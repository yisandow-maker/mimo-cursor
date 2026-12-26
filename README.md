<h1 align="center">Mimo · 猫咪和狗狗指针</h1>

<p align="center">
  谁不想上班的时候逗逗猫呢
</p>

<p align="center">
  <a href="https://github.com/yisandow-maker/mimo-cursor/releases/download/v1.2.2/Mimo-Ragdoll-v1.2.2.exe"><strong>下载 Windows 版</strong></a>　·　
  <a href="https://github.com/yisandow-maker/mimo-cursor/releases/download/v1.2.2/Mimo-Schnauzer-macOS-v1.2.2.zip"><strong>下载 macOS 试用版</strong></a>　·　
  <a href="https://github.com/yisandow-maker/mimo-cursor/releases/tag/v1.2.2">v1.2.2 版本说明与校验值</a>
</p>

<p align="center">
  <img src="docs/chase.gif" width="536" alt="四只猫沿鼠标轨迹追赶逗猫棒，停下后逐渐收步">
</p>

## 为什么做了 Mimo

有天刷小红书，我看到一条视频，里面有只小黑猫跟着鼠标在桌面上跑。当时视频作者说没有代码。我觉得这个点子挺有意思，也想在自己的桌面上养一只，索性就动手搓了一版。

目前已录入黑猫、橘猫和我家可爱的球球！！！

最近又来了同事家的银渐层。看着一脸不好惹，坐下来就开始舔鸡腿。

现在还有一只雪纳瑞。它不爱玩球，最喜欢叼着小兔公仔晃来晃去，等你跟它抢。

<p align="center">
  <img src="docs/ragdoll.gif" width="594" alt="布偶的三个动作，走路、伸爪扒拉文字指针、倒着窝进纸箱">
</p>

## 先把它接到桌面上

这一版默认出场的是雪纳瑞。用过旧版的话，先退出旧版再打开。

- **Windows 10 / 11**　下载 [单文件 EXE](https://github.com/yisandow-maker/mimo-cursor/releases/download/v1.2.2/Mimo-Ragdoll-v1.2.2.exe)，双击运行。双击任务栏通知区的图标，可以轮换雪纳瑞、黑猫、橘猫、布偶和银渐层。右键「切换伙伴」可以直接选。
- **macOS 12 及以上**　下载 [Mac 通用包](https://github.com/yisandow-maker/mimo-cursor/releases/download/v1.2.2/Mimo-Schnauzer-macOS-v1.2.2.zip)，解压后把 `Mimo.app` 拖到「应用程序」。点菜单栏的狗狗图标，可以点播动作，或换成黑猫、橘猫。包内包含 Apple 芯片和 Intel 两种架构。详见 [Mac 使用说明](mac/使用说明.txt)。
- **想先试玩**　下载 [Windows 完整包](https://github.com/yisandow-maker/mimo-cursor/releases/download/v1.2.2/Mimo-Schnauzer-Windows-v1.2.2.zip)，解压后用浏览器打开 HTML 文件。包里还有桌面程序、七套指针和动作预览。

> Windows EXE 未签名。Mac 版由 Windows 交叉编译，仅做临时签名，未经 Apple 公证，尚未在 Mac 真机上验证，系统可能阻止打开。可在[发布页](https://github.com/yisandow-maker/mimo-cursor/releases/tag/v1.2.2)核对 SHA-256，或下载[上一版银渐层](https://github.com/yisandow-maker/mimo-cursor/releases/tag/v1.1.2)。

## 在 Windows 桌面上逗逗它

![黑猫的走路、拍爪、伸懒腰、打滚、喵叫、呼噜、摔倒和睡觉等动作演示](docs/actions.gif)

| 你来试试 | 小猫的反应 |
| --- | --- |
| 慢慢挪动逗猫棒 | 追上来，停在旁边等你再动 |
| 快速划过一段距离再停住 | 伏低身子，扭两下屁股，突然扑上来 |
| 分别按鼠标左键、右键和中键 | 拍左爪、拍右爪、两只爪子一起扑 |
| 按住左键拖动 | 伸个懒腰，把前爪探出去 |
| 上下滚动滚轮 | 猫咪跟着打滚。雪纳瑞原地追尾巴，向上滚往左追，向下滚往右追 |
| 轻轻来回晃几下，再快速晃几下 | 轻晃会呼噜冒爱心，晃猛了会转一圈摔倒 |
| 调节系统音量 | 头顶冒出一个「MEOW!」气泡 |
| 放下鼠标 | 先坐下，再趴下，大约 13 秒后睡着 |

不想等的话，右键托盘图标，打开 **「试试动作」** 就能逐个点播。

<details>
<summary>看四只猫一起扭屁股扑击</summary>

![四只猫伏低身子再扑向逗猫棒](docs/pounce.gif)

</details>

### 写字的时候，它也闲不住

把鼠标移到输入框里，等半秒。小猫会凑近那根长着猫耳朵的竖线，抬爪试探。等它收爪后，轻点一下再松开，就能引它连拍两下。你一长按或拖选文字，它就会让开。

<p align="center">
  <img src="docs/paw.gif" width="476" alt="黑猫和橘猫坐在文字指针旁，先试探着拍一下，再连拍两下">
</p>

<details>
<summary>看贴图 · 爪子是怎么够到指针的？</summary>

前两行是小猫向上伸爪，后两行是指针靠近屏幕底部时换到上方、低头去够。留意爪尖碰到指针时的小火花。

![黑猫和橘猫从上方与下方拍打文字指针的关键帧](docs/paw-frames.png)

</details>

### 雪纳瑞来上班了

![雪纳瑞叼着小兔邀你抢，玩累了抱着它睡觉](docs/schnauzer.gif)

Windows 上，雪纳瑞有一套自己的 17 种指针。用小兔公仔左上角的箭头点击，移到文字上会出现小骨头，悬停链接时狗爪上的小吊牌会晃。切回猫咪就换回逗猫棒。

雪纳瑞会摇着短尾巴追过来，停下就吐着舌头看你。鼠标停下约 12 秒，它会用前爪把小兔扒进窝，抱着入睡。静止满 30 秒，它有 40% 的机会叼住小兔的蓝围巾，左右甩两下，等你来抢，40% 的机会歪着脑袋听声，剩下 20% 继续睡觉。动一下鼠标就会收起动作。想直接看，可以右键托盘图标，打开「试试动作」。听声和汪叫都只播放动画，不使用麦克风。

<details>
<summary>看看公仔指针和滚轮追尾巴</summary>

![小兔公仔和狗狗指针](docs/plush.gif)

![滚轮向上往左追，向下往右追](docs/turn.gif)

</details>

### 银渐层的两个小把戏

![银渐层扒拉文字指针、坐在猫碗里拍毛球、歪头舔鸡腿](docs/silver.gif)

把鼠标停住 30 秒，它有 40% 的机会窝进透明猫碗，抬爪拍毛球。还有 40% 的机会坐下来抬起后腿，眯着眼睛舔肉垫。剩下 20% 继续休息。动一下鼠标，它就回来追逗猫棒。也可以右键托盘图标，在「试试动作」里点「猫碗举爪」或「舔鸡腿」。

### 布偶专属的 30 秒彩蛋

换成布偶，把鼠标停在桌面空白处 30 秒。每次待机只抽一次，**40% 钻纸箱，40% 翻身晒肚皮，20% 继续睡**。动一下鼠标，它就会爬出箱子或翻身站起来。

<p align="center">
  <img src="docs/rest.gif" width="446" alt="布偶从睡梦中钻进纸箱或翻身晒肚皮，然后爬出来、翻身站起">
</p>

<details>
<summary>看贴图 · 从钻进去到爬出来的 72 帧</summary>

前两行是窝在箱子里和躺着呼吸，中间两行是钻箱和翻身，最后两行是被鼠标叫醒后起身。每行从左往右看。

![布偶纸箱与晒肚皮动作的六排逐帧贴图](docs/rest-frames.png)

</details>

## 逗猫棒也会变身

Windows 版给 17 种系统指针画了对应样式。悬停链接时是猫爪，输入文字时是猫耳竖线，后台工作时逗猫棒旁边会转起小金圈。划过窗口边框或拖动边框时，指针会显示调整方向，小猫继续跟随。

![逗猫棒、猫爪、猫耳文字指针、载入动画及八方向调整大小等 17 种系统指针](docs/cursors.gif)

<details>
<summary>看贴图 · 黑猫和橘猫的两套系统指针</summary>

![黑猫和橘猫的系统指针对照图，每只猫各有 17 种样式](docs/pointer-sheets.png)

想长期用一套指针，可以在托盘菜单选择「添加七套系统指针…」，再到 Windows 鼠标属性的「指针」页选择公仔（Mimo - Plush）、逗猫棒、黑猫、橘猫、布偶、银渐层或雪纳瑞方案。退出 Mimo 后，系统方案仍会生效。想让猫咪继续追赶和拍爪，需要运行 Mimo 并开启跟随。

</details>

### 调到自己用着舒服

右键托盘里的伙伴图标就能设置。

| 想要的效果 | 选择 |
| --- | --- |
| 让猫离鼠标远一点 | 「跟随距离」→「远一些」。停下后它还是会跑过来 |
| 改变猫咪大小 | 「大小」有 6 档，从 52 到 160 px，默认 68 px |
| 喜欢原来的鼠标箭头 | 「指针显示」→「保留原箭头」，猫咪继续跟随 |
| 只想用逗猫棒 | 「指针显示」→「仅指针（17 种状态）」 |
| 想让它安静一会儿 | 「减少动作」会停用扒拉和羽毛摆动，也可以「暂停并隐藏」 |

选择 **「退出 Mimo」** 会恢复系统指针方案。如果你另行应用过系统主题，按 `Win + R`，输入 `main.cpl`，到「指针」页选回之前的方案。

## 动画是怎么画出来的

黑猫和橘猫各有 16 组基础动作。下面是绘图程序生成的动作表，一行一个动作，从左到右是 12 帧。桌面追赶时，走路和奔跑还会用到更细的 48 帧循环。

<details>
<summary>展开黑猫和橘猫的完整基础动作表</summary>

| [黑猫 · 查看大图](docs/ink-frames.png) | [橘猫 · 查看大图](docs/ginger-frames.png) |
| --- | --- |
| ![黑猫 16 组基础动作](docs/ink-frames.png) | ![橘猫 16 组基础动作](docs/ginger-frames.png) |

</details>

想自己改一改，可以从 [猫咪轮廓和动作](windows/art/draw.py)、[布偶的花纹和尾巴](windows/art/plume.py)、[钻箱与翻身](windows/art/loaf.py)、[银渐层的眼神和猫碗](windows/art/silver.py)、[雪纳瑞的胡子和叼公仔动作](windows/art/schnauzer.py) 入手。想看小猫怎么记住拐角、在急停后慢慢减速，可以读 [Trail.cs](windows/desktop/Trail.cs)。

## 从源码构建

### Windows 与离线网页

需要 64 位 Windows、Python 3.12、.NET Framework 4.x 自带的 C# 编译器，以及微软雅黑和 Segoe UI 字体。先在仓库根目录打开 PowerShell。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

从 v1.0.0 起，Windows 版和离线试玩页共用[版本号](windows/art/mimo_version.py)。修复问题或微调手感升补丁号，新增动作或猫咪升次版本号，不兼容的改动升主版本号。

构建会从绘图代码生成四只猫和雪纳瑞的动画、七套系统指针和两个可以单独使用的文件。

| 文件 | 用法 |
| --- | --- |
| `result/Mimo-Ragdoll-v1.2.2.html` | 双击用浏览器试玩，不更改系统指针 |
| `result/Mimo-Ragdoll-v1.2.2.exe` | 双击启动桌面版。双击托盘图标换伙伴，右键打开设置 |

网页里可以拖公仔或毛线球、点桌上的文件，还能打开「动作图鉴」和「指针图鉴」。这些互动只在网页中生效。

要同时运行隐藏窗口自检和网页逻辑测试，请先安装 Node.js 18 或更高版本，再执行 `.\.venv\Scripts\python.exe build.py --test`。自检不会接管桌面指针。

### macOS

Mac 版默认是雪纳瑞。解压 macOS 包，拖动 `Mimo.app` 到「应用程序」，打开后点菜单栏的狗狗图标。可点播叼公仔邀抢、歪头、抱着睡觉、追尾巴和扑击，也可以切换黑猫、橘猫。详见 [Mac 使用说明](mac/使用说明.txt)。

默认保留系统指针，旁边显示会晃的小兔。想换成整套公仔指针可以选用 [Plush.cape](mac/Resources/Plush.cape)。系统指针由 Mousecape 管理，切换伙伴或退出应用时不会自动还原。

需要自行编译时，先安装 Xcode 命令行工具，再在仓库根目录运行以下命令。

```sh
zsh mac/Build.command
```

脚本先测试动作控制器，再将应用生成到 `build/` 的独立子目录中，并打印路径。应用仅在本地临时签名，未经 Apple 公证。尚未完成 Mac 真机验证。仓库已附构建所需的图集。更新绘图后，可在 Windows 完成动画构建后运行 `python mac/prepare.py` 刷新 Mac 雪纳瑞素材。

## 数据与源码

应用在本机处理鼠标位置、鼠标按键、滚轮和指针类型。Windows 版会根据系统输出音量的变化触发喵叫气泡。运行时不录音、不联网，短期鼠标轨迹只保留在内存里。

- [Windows 桌面程序](windows/desktop/) 包含轨迹跟随、系统指针、文本互动和待机逻辑。
- [绘图和动画](windows/art/) 使用 Python 与 Pillow 生成逐帧素材。
- [网页试玩](windows/web/) 包含离线模板和模拟交互测试。
- [Mac 版](mac/) 包含 AppKit 源码、动作测试和本地构建所需的图集。
