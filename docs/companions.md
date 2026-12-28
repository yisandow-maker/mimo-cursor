# 直接增删桌面伙伴

新开窗口制作宠物，请先读[新宠物开发规范](new-pet.md)。本文说明现有宠物的安装、开发工具和构建方式。

## 给使用者

1. 打开 Mimo 1.7.0 或更新的桌面版。在图鉴左上方点 **打开宠物文件夹**，也可以从 Windows 托盘右键菜单或 Mac 菜单栏进入。
2. 解压分享包，把含有 `pet.json` 的那一层文件夹整个拖进去，例如 `pets/球球/pet.json`。等一两秒，在图鉴里点新伙伴。重名副本会自动编号。
3. 想暂时停用，就把整只伙伴的文件夹挪到别处。移走正在使用的伙伴会自动切换，全部移出后托盘或菜单栏仍可打开文件夹。移回来就恢复了。

Windows 使用 `%LOCALAPPDATA%\Mimo\pets`，Mac 使用 `~/Library/Application Support/Mimo/pets`。首次启动自动放入内置伙伴。重启和升级保留用户目录，不会强行补回删掉的宠物。已装入系统的指针方案仍由用户管理。

没有看到新伙伴时，先检查是否多套了一层目录、文件是否复制完成，以及是否已达到 10 只。菜单展开时会延后切换。对已加载的伙伴，若新内容不完整会沿用上一份有效素材。替换整套素材时建议先移出旧目录，等图鉴更新后再放入新目录。请只使用可信来源的素材。

## 给创作者

先读[宠物包制作规范 v1](pet-pack-v1.md)。新伙伴建议复制工具包中的一个模板，再替换身份与画面。发布包只放数据和素材，原始的源码目录不要直接分发。

- 收到创作者工具包后，解压并双击「宠物包规范与检查.html」，选择包含 pet.json 的单只宠物文件夹。所有检查都在本机进行。
- 在仓库根目录运行 `python -m core.pet_kit result/Mimo-Pet-Kit-v1`，生成离线页面、四只默认宠物的模板与同名 ZIP。命令按当前源码名单取模板，目标路径需不存在。需要 Python 3.12+ 和 Node.js 18+，只对可信的项目源码运行。
- 自动检查已解压的外部发布包时运行 `node tools/pet-kit/check.cjs "单只宠物的路径"`。可一次指定多个目录。任一包不符合规范时退出码为 1。该命令不导入 pet.py。

程序直接读取文件夹里的 `pet.json`、`sprites/`、`icons/`、`cursors/` 以及有附加动作时的 `actions/*.png`。两个桌面平台使用同一份文件。无需安装 Python，也不会执行文件夹内的脚本。可直接复制一份完整的伙伴，在副本里修改 `pet.json` 的 name 和配套图像。文件夹名是这份副本的身份，可以用中文。保持文件名、图像尺寸、帧顺序、字段格式和动作编号不变。PNG 与 ICO 图标都要更新。

仓库内的 `pet.py`、绘图脚本和动作 JSON 供开发者制作内容。更改定义后，在仓库根目录执行 `python -m core.packs qiuqiu` 刷新球球的 `pet.json`，省略 ID 则刷新全部。把生成的文件与素材一起分享即可。每只最多 8 个附加动作。全新的输入事件和动作播放逻辑仍需升级本体。

## 调整首次安装的预置名单

下面只用于开发、测试首次安装的内容与离线 HTML 试玩页。普通用户增删宠物无需以下步骤。

在仓库根目录打开 PowerShell。下面的例子只操作一份副本，移出后保留副本供继续编辑。

```powershell
Copy-Item -LiteralPath pets/qiuqiu -Destination pets/second-ragdoll -Recurse
python build.py --test
Move-Item -LiteralPath pets/second-ragdoll -Destination work/second-ragdoll
python build.py --reuse-art --test
```

首次构建会显示两只布偶，复制的伙伴有独立的 ID、菜单和指针方案。第二次构建只保留原来的布偶。新增伙伴时建议在自己的 `pet.py` 中填写独特的名字和显示顺序。默认先按 order 排序，再按目录名排序。默认伙伴 ginger 缺席时自动选择第一只。

源码中的文件夹名是稳定 ID，以小写英文字母开头，只用小写英文字母、数字、下划线或短横线。旧伙伴的 original 和 theme 用于兼容已有 Windows 方案，复制后自动使用新目录名生成方案。请只构建可信来源的伙伴，Python 定义会在构建机上执行。运行时无需 Python。

## 每只伙伴包含什么

| 文件或目录 | 用途 |
| --- | --- |
| pet.py | 继承品种，定义名称、顺序、动作、配色、文本指针间距等 |
| sprites/ | 每个基础动作一张 PNG，另有步态、镜像文字、扒拉指针、扑击等帧组 |
| actions/ | 可选的附加动作。每个动作一对同名 JSON 和 PNG |
| icons/ | tray.ico、tray.png 分别给 Windows 和 Mac，网页复用 PNG。可选 app.ico 用于默认伙伴 |
| cursors/ | 17 个 CUR 或 ANI 文件与 384 字节的 ears.bin 耳尖定位数据 |
| art/ | 可选的绘图源码。自带完整素材的伙伴可以省略此目录 |

`species/` 提供 Pet、Cat、Dog，`breeds/` 提供可继承的品种。新增造型可以直接在自己的 pet.py 中继承 Cat 或 Dog 并指定 rig。普通构建只读取伙伴自身的成品图，公共程序不依赖具体的绘图脚本。逗猫棒、小兔工具和应用品牌资源是全局共用的。

## 改动作与外观

Windows 1.10.0 起，自由闲逛会读取构建时写入程序的性格参数。每只伙伴可在自己的 `pet.py` 中定义 `roam = (45, 75, 35, 100)`。四项依次是主动寻找间隔的下限和上限（秒）、适合扑击时的概率（百分数）、坐下及睡眠时间相对基准的百分数。间隔范围为 18–3600 秒，概率范围为 0–100，时长范围为 25–400。程序按宠物包的 id 匹配，未收录的外部伙伴用上述默认值。修改后要重新构建 Windows 版，分享包 v1 的 `pet.json` 不增加字段。

Windows 1.14.0 起，`pet.py` 可单独设置 `cursor_pounce = 30`（0–100 的整数），表示鼠标靠近时选择追扑的百分比，其余情况会跑开。未收录的伙伴默认 30%。`roam` 的第三项只控制扑向桌面物件的概率。右键托盘头像选择「追扑鼠标概率」可按宠物文件夹名保存本机偏好，选「性格默认」会清除当前伙伴的覆盖值。这项设置不写入分享包。

- 网格为每帧 128 × 128、每行 12 帧。前 16 个基础动作各一行。walking、running 各四行，strides 十二行，mirrored 两行，pounce 五行，paw 二十行。文件名和行数由 `core/catalog.py` 校验。
- `idle` 可留空或定义两个通用待机动作。存在时 rest.png 六行，按两个循环、两个进入、两个退出排列。带公仔的造型还带 turn 和 tug 各四行，开启拖拽拔河后需提供三行 slide。Windows 1.15.0 起，可用 `tug_grip_y` 在 1–127 之间指定拖动时鼠标抓点距原帧顶边的像素数。未设置时沿用旧动作的高度变化。参考雪纳瑞目录。
- 追加待机或整蛊可参考球球的 actions/knead 和 actions/prank。PNG 三行依次为进入、循环和退出。JSON 指定 name、exit、order、kind、loop_ms 和 cover_ms。kind 为 idle 时参与静止 30 秒后的随机展示，共享 80% 概率，剩余 20% 继续睡。prank 使用一次性时间轴，仅手动触发。
- Windows 的 paw_clearance 表示文本指针点击位置与爪子接触点之间的最小距离，按宠物显示尺寸的千分比设置。调整爪子后运行完整测试。
- 在 Windows 上运行 `python windows/art/render.py qiuqiu`，只重画这一只并比对素材。确认需要覆盖该伙伴的成品图时追加 `--write`。直接编辑 PNG 的伙伴无需运行绘图命令。

## 构建和验收

Windows 环境要求见 [README](../README.md)。下列命令均在仓库根目录执行。

```sh
python -m unittest discover -s tests
python build.py --test
python tests/folder_builds.py
```

最后一条会在临时目录实际增删文件夹，重新构建 Windows 和离线试玩页，并检查 Mac 资源。用 `--reuse-art` 只复用公共工具，所有宠物仍会从目录重新读取。临时发一个子集可用 `python build.py --pets schnauzer qiuqiu`。

在 Mac 上运行 `zsh mac/Build.command`。可在命令末尾按展示顺序附上伙伴 ID。两端都按同一份名单取图，Mac 直接读取各动作帧组，Windows 在构建时拼接。

运行 Windows 桌面程序时加 `--check-library` 可以在独立临时目录里测试热插拔，不会更改用户的宠物文件夹。
