# Mimo 新宠物开发规范

一个窗口负责一只宠物。交付时要能独立加载、在桌面尺寸下认得出、动作连贯，并可单独合并。本文按 Windows 1.16.0 和宠物包 v1 编写，后续以当前分支的代码和测试为准。

## 新窗口从这里开始

在本机打开 Mimo 仓库，复制下面的提示词。只改第一行即可，有照片、名字或动作偏好时可以一起附上。

```text
开发一只柴犬，活泼，喜欢叼玩具。
先读 docs/new-pet.md，按独立工作树流程完成这一只宠物。已有对应工作树就接续。
自行补齐未指定的设计细节，先做小尺寸外观和动作样张，再完成整套素材、性格、测试和预览。
只在自己的工作树开发，不切换我的桌面，不合并或推送。交付时列出预览路径、检查结果、未验证项和需要主窗口处理的事项。
```

收到任务后，简要说明宠物 ID、模板、外观特征和一个标志动作。按用户给出的参考图和偏好设计。用户要求先看稿时先交样张，否则继续完成整套。遇到身份冲突或需要修改公共能力时，先说明影响，继续能独立完成的部分。

## 1. 先隔离工作目录

以下用 PowerShell。`shiba` 是示例，换成目标 ID。先查重、核对集成提交和已有工作树。

```powershell
$main = git rev-parse --show-toplevel
$base = git -C $main rev-parse HEAD
$id = 'shiba'
if ($id -cnotmatch '^[a-z][a-z0-9_-]*$') { throw '请使用小写英文开头的宠物 ID' }
$branch = "pet/$id"
$root = Join-Path (Split-Path $main -Parent) "pet-$id"
git -C $main worktree list
git -C $main status --short --branch
git -C $main log -1 --oneline $base
git -C $main branch --list $branch
git -C $main ls-tree --name-only ($base + ':pets')
Test-Path -LiteralPath $root
```

- **新任务**。确认 ID、分支和目录都未占用，再执行下面的创建命令。基准用集成分支当前提交，不包含未提交文件。
- **接续任务**。已有工作树时把 `$root` 设为实际路径，跳过创建。分支存在但未检出时用 `git -C $main worktree add $root $branch`。目录已有其他内容或另一个窗口正在编辑同一只宠物时，先核实归属，不强行覆盖或重置。

```powershell
# 仅首次创建
git -C $main worktree add -b $branch $root $base
if ($LASTEXITCODE) { throw '请检查分支和路径' }
```

```powershell
# 新建和接续都要核对位置
Set-Location -LiteralPath $root -ErrorAction Stop
git status --short --branch
git log -1 --oneline
if ((git branch --show-current) -ne $branch) { throw '分支与任务不符' }
```

之后的命令都从本窗口的工作树根目录执行。新开的终端或工具调用可能回到原目录，显式指定工作目录，按需重设 `$id` 和 `$py`。

| 位置 | 本窗口的职责 |
| --- | --- |
| `pets/<id>/` | 定义、绘图源码、动作、成品图、指针、图标与生成的清单 |
| 本工作树的 `work/`、`result/`、`_control/` | 样张、构建和测试结果，不提交 |
| 其他宠物、`species/`、`breeds/`、`core/`、`windows/`、`mac/`、公共测试与版本号 | 默认只读。新增物种、输入事件、通用渲染或协议改动交给主窗口协调 |
| 正在运行的 Mimo 目录、`%LOCALAPPDATA%\Mimo` | 本人正在使用的程序、宠物库和偏好。并行开发默认不替换、不安装、不改设置 |

Windows 桌面本体是单实例。各窗口可分别生成预览和运行隐藏自检，桌面切换由主窗口统一处理。

## 2. 选模板，定外观和行为

| 源码模板 | 适合参考的能力 | 画面参考 |
| --- | --- | --- |
| [ginger](../pets/ginger/pet.py) | 虎斑、慢节奏、两个专属待机 | [橘猫帧图](ginger-frames.png) |
| [silver](../pets/silver/pet.py) | 浅色轮廓、梳毛与空翻跑酷 | [银渐层](companions.gif) |
| [qiuqiu](../pets/qiuqiu/pet.py) | 长毛、附加待机和手动整蛊 | [布偶](companions.gif) |
| [schnauzer](../pets/schnauzer/pet.py) | 狗、公仔、追尾巴与拔河 | [雪纳瑞](companions.gif) |

[源码校验](../core/catalog.py)当前只接受 `cat` 和 `dog`。例如开发兔子时，可以先做造型和动作样张，把新物种需求交给主窗口，不要把兔子伪装成猫提交。内置名单和运行时宠物库各有 10 只上限，合并前核对总数。

新建时复制能力最接近的模板，以下以柴犬为例。已有宠物跳过复制。

```powershell
$template = 'schnauzer'
if (Test-Path "pets/$id") { throw '宠物目录已存在' }
Copy-Item -LiteralPath "pets/$template" -Destination "pets/$id" -Recurse -ErrorAction Stop
```

**先画能识别它的几帧。** 在 `result/预览/<id>/` 留一张对照图，展示 128 像素原帧、68 像素桌面效果和 40 像素头像。检查至少两处辨识特征，例如柴犬的立耳、白口罩与卷尾。用待机、走路中段、扑击腾空和一个标志动作验证造型，再铺开整套动作。未指定特殊画风时沿用项目的圆润轮廓、清楚的色块和克制的高光。

- 头身比例、花纹位置、脚底基线和朝向保持一致。左右翻转都要看，浅色与深色背景上都要看清脸、耳朵和脚。
- 走路时支撑脚不打滑，奔跑有收腿和腾空。转身要有重心变化，耳朵和尾巴可稍微滞后。循环首尾不能闪跳，专属动作要能自然进入和退出。
- 性格同时体现在动作和节奏上。活泼的狗可以短暂停顿再冲出去，慵懒的猫可以先盯住目标再压低身子。优先用已有播放机制设计一个标志动作。
- 逐项检查脸、身体、图标、文字、指针和道具，清理模板残留。绘图代码只依赖本宠物目录和公共模块，避免从其他宠物目录取图。

## 3. 定义宠物和性格

`pets/<id>/pet.py` 是源码入口，`pet.json` 由命令生成。以下是沿用雪纳瑞能力的柴犬示例，动作名称必须和实际画面一致。没有公仔的猫可直接参照 [ginger](../pets/ginger/pet.py)。

```python
from species import Dog

class Companion(Dog):
    rig = 'dog'
    name = '柴犬'
    order = 60
    paper, floor = 0xffebcf, 0xf3c18c
    idle = (('invite', '叼玩具邀请', '放下玩具'), ('listen', '歪头听声', '竖起耳朵'))
    labels = {14: '汪一声'}
    plush = True
    chase = True
    tug = True
    tug_grip_y = 16  # 可选，配合雪纳瑞新拔河帧
    paw_clearance = 104
    roam = (30, 48, 55, 85)
    cursor_pounce = 60
```

- 源码目录名是稳定 ID，匹配 `[a-z][a-z0-9_-]*`。显示名在源码中限 1–6 个字符，建议 2–4 个汉字。按 `order`、ID 排序，新宠物建议从 60 起错开。删除模板继承来的旧身份字段 `original`、`theme`，新方案名自动生成。改名时保留目录 ID。
- `rig` 描述使用的造型，改它不会自动重画素材。`paper` 和 `floor` 分别是背景和地面 RGB 色。`paw_clearance` 为显示尺寸的千分数，取 1–250，默认 95，须通过爪子接触测试。
- `idle` 为空或恰好两组，每组为动作 ID、显示名、退出名。`plush` 需要两组待机，`chase` 和 `tug` 需要 `plush`。`tug_grip_y` 是可选的固定抓点高度，仅用于拔河。按 128 像素原帧设置为 1–127，未设置时沿用 83 到 90 的过渡。**`chase` 是追尾巴，追鼠标看 `cursor_pounce`。**
- `roam = (最短间隔秒, 最长间隔秒, 扑物件概率, 休息时长百分比)`。间隔 18–3600 秒，前者不大于后者。第三项 0–100，只在物件适合扑击时判定。第四项 25–400，100 为基准，越大休息越久。全部填整数。

| 性格参考 | 主动找物件 | 扑物件 | 休息时长 | 追扑鼠标 |
| --- | --- | --- | --- | --- |
| 橘猫 | 75–120 秒 | 15% | 145% | 15% |
| 默认 | 45–75 秒 | 35% | 100% | 30% |
| 雪纳瑞 | 22–38 秒 | 65% | 70% | 70% |

`cursor_pounce` 取整数 0–100。闲逛时每次有效靠近判定一次，追扑或跑开。追扑只扑一次，起跳后锁定落点，扑完冷却 2.4 秒。「减少动作」停用追扑、快跑和物件互动。托盘里为某只宠物设过概率时，选「性格默认」才能看到源码默认值。

**Windows 的性格参数随程序构建，按宠物 ID 匹配。** v1 分享包不带 `roam` 和 `cursor_pounce`。未收录的新 ID 热加载后采用默认性格，改 `pet.json` 无法验证这两项。要测试新性格，重新构建并检查 `work/windows/catalog.json` 中本宠物的数值。

## 4. 画动作，配好图标和指针

完整文件名、能力依赖和帧序见[宠物包制作规范 v1](pet-pack-v1.md)。每帧 128 × 128，透明 PNG，每行 12 帧，宽 1536 像素。先从左到右，再从上到下。以下帧号从 0 开始。

| 素材 | 核对要点 |
| --- | --- |
| `sprites/` 基础动作 | 编号 0–15 各 1 行。即使追尾巴、拔河覆盖了原动作，也保留原文件 |
| `walking`、`running`、`strides` | 前两张各 4 行，短步幅 12 行，三档各 48 帧。检查慢走、加速与停下 |
| `mirrored`、`paw` | 2 行反向睡觉和发声，文字保持正向。爪子 20 行，上下两组各 120 帧。检查文本热点无遮挡 |
| `pounce` | 5 行共 60 帧，首尾接待机，第 31 帧起跳、第 46 帧接触。物件扑击和指针追扑共用，水平位移由控制器处理。参考[扑击](pounce.gif) |
| `rest`、`turn`、`tug`、`slide` | 成对待机用 6 行。公仔模式加 `turn` 和 `tug` 各 4 行，开启拖拽拔河再加 `slide` 3 行 |
| `actions/` | 最多 8 个附加动作。源码同名 JSON 和 3 行 PNG 配对，按 `order` 和文件名排序。ID 不与成对待机重复 |
| `icons/`、`cursors/` | 40 × 40 的 `tray.png`、多尺寸 `tray.ico`、4 个 ANI、13 个 CUR、384 字节的 `ears.bin`。换耳形或头部位置后重新核对 16 个动作 × 12 帧的耳尖坐标和指针热点 |

附加动作可参照[踩奶](../pets/qiuqiu/actions/knead.json)或[手动整蛊](../pets/qiuqiu/actions/prank.json)。`kind=idle` 的三行是进入、循环、退出，可随机出现。`kind=prank` 的三行是准备、发现、跑开，只手动点播。`loop_ms` 和 `cover_ms` 在源码中均为 1–10000 的整数。动作编号 16、17 留给成对待机，18 固定为扑击，附加动作从 19 开始。别手工改编号数组。

**绘图方式按素材选择。** 直接制作成品 PNG 时无需运行重绘脚本，确保指针和图标同步更新。沿用项目绘图代码时，修改本宠物 `art/` 中的绘制逻辑，先看 [render.py](../windows/art/render.py) 和模板的 `art/painter.py`。公共绘图器根据 `painter.style` 调用现有模块，复制模板后保留它引用的本地模块名。只改 `pet.py` 或随意增加 `style` 数字不会产生新造型。

## 5. 生成、检查和预览

在自己的工作树根目录运行。请使用 Python 3.12，也可把 `$py` 指向已装依赖的虚拟环境。需 Pillow ≥ 10.4、Node.js ≥ 18，完整构建环境见 [README](../README.md)。仅对可信源码执行 Python，收到外部分享包时直接用 Node 检查器。

```powershell
$py = 'python'
& $py -c "import sys, PIL; print(sys.version, PIL.__version__)"
node -v
```

**只在采用项目绘图器时运行下一段。** `--write` 会覆盖当前宠物的成品素材，先核对目标 ID 和绘图源码，保留手绘修改。不加 `--write` 时只比对，发现与现有成品不一致就会停下。

```powershell
if ((git branch --show-current) -ne "pet/$id") { throw '请重新核对工作树和宠物 ID' }
& $py -X utf8 windows/art/render.py $id --write
if ($LASTEXITCODE) { throw '绘制失败' }
& $py -X utf8 windows/art/render.py $id
```

**每只宠物都要跑清单、导出和校验。** 先处理所有不完整的宠物目录，指定 ID 仍会扫描其他 `pet.py`。每次导出用新目录，防止残留旧动作。`$dest/$id` 是可分享的纯素材目录，避免把含脚本的源码目录发给用户。

```powershell
if ($id -cnotmatch '^[a-z][a-z0-9_-]*$' -or !(Test-Path "pets/$id/pet.py")) { throw '请先设置正确的宠物 ID' }
if ((git branch --show-current) -ne "pet/$id") { throw '请重新核对工作树和宠物 ID' }
& $py -X utf8 -m core.packs $id
if ($LASTEXITCODE) { throw '生成 pet.json 失败' }
$dest = "result/packs/$id-" + [guid]::NewGuid().ToString('N')
& $py -X utf8 -c "from pathlib import Path; import sys; from core.catalog import discover; from core.packs import export; export(discover(selected=[sys.argv[1]]), Path(sys.argv[2]))" $id $dest
if ($LASTEXITCODE) { throw '导出失败' }
node tools/pet-kit/check.cjs "$dest/$id"
if ($LASTEXITCODE) { throw '分享包检查失败' }
& $py -X utf8 -m unittest discover -s tests
if ($LASTEXITCODE) { throw '单元测试失败' }
& $py -X utf8 build.py --test
if ($LASTEXITCODE) { throw '构建或自检失败，查看上方失败阶段' }
```

第一次构建生成公共工具，后续可用 `build.py --reuse-art --test` 加速。`--reuse-art` 仍读取每只宠物的成品素材。隐藏自检不会接管用户的桌面。名单变化后，网页脚本会验证图鉴边界和播放，部分专为内置四只编写的场景会跳过。

### 交付前逐项看一遍

- [ ] `work/windows/catalog.json` 中 ID、显示名、性格和动作顺序正确。`pet.json` 与源码同步，导出包检查通过，目录中没有 Python 或绘图脚本。
- [ ] 核对实图和 GIF。`result/预览/` 中的 `Mimo-Pounce-*`、`Mimo-CursorPounce-*`、`Mimo-Escape-*` 分别检查扑击、追扑指针和跑开。另留单宠小尺寸对照图和标志动作动图，不能只看构建日志。
- [ ] 重点看 52、68、160 像素下的轮廓、左右朝向、脚底、耳尖、文字和爪子。专属动作能进能退，手动整蛊不混入随机待机，公仔不悬空。
- [ ] 检查结果分开写明自动化、自看预览、桌面实测和 Mac 实测。离线网页只演示跟随，不能证明 Windows 闲逛或 Mac 真机表现。未验证的项目如实记录。
- [ ] `git status --short` 和 `git diff --check` 核对范围。新文件也要逐项看。用户要求提交时仅暂存 `git add -- "pets/$id"`，执行 `git diff --cached --stat` 和 `git diff --cached --check`，确认无其他改动后在自己的分支本地提交。

## 6. 给主窗口的交接单

```text
宠物名 / ID / 模板 / 两个外观特征
工作树绝对路径、分支、起点提交、当前提交或未提交状态
标志动作、触发方式、闲逛参数、追扑鼠标概率
小尺寸对照图、动作 GIF、纯素材包的绝对路径
通过的检查、未验证项、已知问题、需协调的公共改动
```

主窗口整合时复核 ID、名单上限、显示顺序、能力依赖和性格。合并后重新构建全名单，按需运行 `tests/folder_builds.py`。已有安装保留本机宠物库，新增内置宠物不会自动补进旧库。需要体验时由主窗口将导出的单宠目录放入图鉴打开的宠物文件夹，避免覆盖同名自定义素材。更新版本、切换桌面与对外发布分别按用户要求处理。
