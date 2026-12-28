<h1 align="center">Mimo · 桌面伙伴</h1>

<p align="center">动一动鼠标，带它跑一圈。要专心的时候，就让它自己去玩。</p>

<p align="center">
  <img src="docs/companions.gif" width="980" alt="橘猫大爷坐、布偶球球钻纸箱、银渐层空翻跑酷、雪纳瑞叼兔等你玩">
</p>

<p align="center">
  <strong><a href="https://github.com/yisandow-maker/mimo-cursor/releases/download/v1.16.0/Mimo-Windows-v1.16.0.exe">下载 Windows 版</a></strong>
 　·　 <strong><a href="https://github.com/yisandow-maker/mimo-cursor/releases/download/v1.16.0/Mimo-macOS-v1.16.0.zip">下载 Mac 试用版</a></strong>
 　·　 <a href="https://github.com/yisandow-maker/mimo-cursor/releases/tag/v1.16.0">v1.16.0 更新说明</a>
</p>

## 第一次见面

**Windows 10 / 11**　下载单文件 EXE，双击运行。第一次出场的是橘猫。双击任务栏通知区的头像打开图鉴，右键打开菜单。下次启动会记住上次的伙伴、活动模式、大小和指针设置。

**macOS 12 及以上**　解压 ZIP，把 Mimo.app 拖到「应用程序」。点菜单栏头像，选择「打开伙伴图鉴」。支持 Apple 芯片和 Intel。**Mac 版使用临时签名，未经 Apple 公证，尚未在 Mac 真机验证，系统可能阻止打开。** [查看 Mac 使用说明](mac/使用说明.txt)

已有旧版请先退出。升级会保留自己的宠物库。如果图鉴里少了新动作，下载[两端通用的宠物素材包](https://github.com/yisandow-maker/mimo-cursor/releases/download/v1.16.0/Mimo-Pets-v1.16.0.zip)，点「打开宠物文件夹」，先把要更新的旧文件夹移到别处备份，再放入解压出的同名文件夹。首次使用无需另下素材。

## 跟着鼠标，还是自己玩？

| 跟随鼠标 · Windows 和 Mac | 自由闲逛 · Windows |
| :---: | :---: |
| ![沿鼠标走过的路线追赶逗猫棒和小兔公仔](docs/chase.gif) | ![闲逛时遇到指针，回头追上去扑一下](docs/cursor-pounce.gif) |
| 慢慢移动，看它迈小步。突然加速，它会跑起来。 | 在整个桌面散步，主动找东西玩，也会躲开鼠标。 |

**想逗逗它**，试试滚动滚轮。猫咪会打滚，雪纳瑞会追自己的尾巴。把小兔公仔拖走，看看雪纳瑞肯不肯松口。停下鼠标等一会儿，球球也许已经钻进了纸箱。

**想专心工作**，在 Windows 图鉴右上角选「自由闲逛」。猫咪的逗猫棒和雪纳瑞的小兔公仔会留在指针旁。鼠标靠得太近，它可能加速跑开，也可能转身扑一下。右键托盘头像可以单独调整每只伙伴的「追扑鼠标概率」。开启「减少动作」后，它会慢慢走开。

| 伙伴 | 可以试试 | 闲逛时主动寻找物件的间隔 | 默认追扑鼠标概率 |
| --- | --- | ---: | ---: |
| 橘猫 | 等它坐下，看看脚底的肉垫 | 75–120 秒 | 15% |
| 布偶球球 | 点播「露馅了」，这是只在手动播放时出现的彩蛋 | 45–75 秒 | 40% |
| 银渐层 | 点播「空翻跑酷」，闲逛时留片空地给它助跑 | 55–85 秒 | 25% |
| 雪纳瑞 | 等它叼来兔子，和它玩拔河 | 22–38 秒 | 70% |

## 在图鉴里慢慢看

点缩略图就能放大、暂停和重播。鼠标移入图鉴时，桌面伙伴暂时让开，指针特效继续显示。移出图鉴，它就回来。

![Windows 伙伴图鉴，雪纳瑞正在叼兔等你玩](docs/guide.png)

[看逗猫棒的 17 种指针状态](docs/cursors.gif)　·　[看小兔公仔的 17 种指针状态](docs/plush.gif)　·　[看四只伙伴扑击](docs/pounce.gif)

Mac 默认保留系统指针，在旁边显示挂件。两端的「指针图鉴」都展示 Windows 指针素材，预览不会修改系统指针。

## 换一只，或者自己做一只

把含有 `pet.json` 的完整文件夹放进宠物库，等一两秒，新伙伴就会出现在图鉴里。把文件夹移出即可停用。桌面程序直接读取素材，最多同时列出 10 只伙伴。

- [增删伙伴和更新已有素材](docs/companions.md)
- [宠物包格式、动作编号和素材尺寸](docs/pet-pack-v1.md)
- [从零开发一只新宠物](docs/new-pet.md)

## 从源码构建

**Windows** 需要 64 位 Windows、Python 3.12、Node.js 18 或更高版本、.NET Framework 4.x 的 C# 编译器、微软雅黑和 Segoe UI 字体。在仓库根目录运行以下命令，桌面 EXE 和离线试玩 HTML 会生成到 `result/`。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py --test
```

**Mac** 安装 Xcode 命令行工具后，在仓库根目录运行 `zsh mac/Build.command`。脚本会测试动作控制器，在 `build/` 下生成本机架构的应用并临时签名。

两端共用 [宠物素材](pets/) 和指针图鉴。修改公共指针绘图后，运行 `python mac/prepare.py` 更新 Mac 主题和共用图鉴，再重新构建两端。

## 本地数据

Mimo 在本机处理鼠标位置、按键、滚轮和指针类型，短期鼠标轨迹只保留在内存里。Windows 还会读取系统输出音量的变化来触发动作。桌面程序不联网、不录音。宠物库和偏好保存在本机。
