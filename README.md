# 借影搭桥

民国年间，一个在外读大学的戏班子弟赶回家，见了父亲最后一面。父亲只留下三个字，“那盏灯”。玩家回到戏班，在旧账本、家书和未完成的全家福皮影里寻找答案。

## 先选一个入口

- **[UE 5.9 三维工程](./JYBridge/)** 是当前开发主线。六个剧情地点共用一座可行走的院落，第一人称探索，共 20 步。需在 Windows 的 Unreal Editor 中运行，未打包独立 EXE。
- **[网页试玩包](./借影搭桥-试玩版.zip)** 可独立下载，解压后打开 index.html。此版为早期 2D 玩法，画面和进度系统与 UE 版有区别。
- **[Blender 源文件](./制作/三维布景/)** 中，打开 [15 号写实院落](./制作/三维布景/15-借影搭桥-写实院落.blend) 查看总场景。03 号为独立窗口，06 号为可拆院落，13 号为四影动作。屋顶模型与结构图在 [R02 文件夹](./制作/三维布景/R02-整院封顶/)。
- [31 项交付核查](./JYBridge/验收记录/写实版/交付核查.md) 和[实机截图与验收记录](./JYBridge/验收记录/写实版/) 包含材质来源、路线和走跑测试。剧情与分工文档保留设计过程，当前实现以工程为准。

## 在 Windows 打开三维版

1. 安装 Unreal Engine 5.9，勾选 Templates and Feature Packs（模板和功能包）。下载并解压整个仓库，或用 Git 克隆，建议放在磁盘根目录附近。
2. 在仓库根目录打开 PowerShell，执行以下命令。脚本只补齐缺失的 UE 自带角色和输入资源，首次复制前会校验 SHA-256。已有文件原样保留。

```powershell
.\JYBridge\Start-JYBridge.ps1
```

若找不到引擎，可指定安装位置，例如 `.\JYBridge\Start-JYBridge.ps1 -EngineRoot 'D:\Epic Games\UE_5.9'`。加 `-PrepareOnly` 只准备依赖。若系统限制运行脚本，可手动将引擎目录下 `Templates\TemplateResources\High\Characters\Content` 与 `Input\Content` 中的内容分别复制到工程的 `Content\Characters` 和 `Content\Input`，再打开 `JYBridge.uproject`。

3. 等待着色器编译，确认关卡为 `/Game/JY/Playhouse`，在编辑器中选择“选定视口”，按 **Alt + P**，单击视口获得焦点。保留工程启用的 PythonScriptPlugin 和 EditorScriptingUtilities。游戏逻辑依赖编辑器的 Python 回调，普通打包无法带出这套逻辑。

| 操作 | 按键 |
| --- | --- |
| 行走和转向 | WASD 和鼠标，单按或长按为走 |
| 跑步 | 0.28 秒内双击同一方向并按住，转弯自动降速 |
| 跳过序幕、调查、继续 | E |
| 解谜与工序 | 主键盘 1、2、3 |
| 通关后重新开始 | R |

跟随引导从空戏台出发，依次到东厢影箱、西厢书桌、幕后练功房、雕刻工坊，再回到台前点灯。UE 版目前需一次玩完，尚无跨会话存读档、手记回看和完整三封信浏览。配乐为临时音轨。

## 网页版玩法

新游戏以黑屏逐字序幕开场。文字显完后点击屏幕，或按回车、空格入戏。有未完成的存档时可直接续戏。菱形标出可调查物件，点击寻物可显示名称。点击地面左右移动，点击目标自动走近。按红点提示完成工序。手记可重读已经发现的材料。浏览器允许本地存储时自动保存章节和线索，使用同一浏览器和路径可续玩。

当前六场试玩采用美术展示稿和程序生成的临时角色、配乐与音效。场景和热点配置在 game/story.js，文字在 game/notes.js，声音在 game/audio.js。后续替换正式底图时需同步校准热点百分比坐标。

剧情目录含大纲、对白、人物、笔记、场景设计和史料摘录。美术目录含团队展示稿、修订建议与讨论用参考图。制作目录含三人分工及讨论摘要。

本仓库团队拥有权利的原创内容采用 MIT 许可证。参考游戏截图、引述史料及其他第三方内容的权利归原权利人，团队许可证仅适用于团队拥有权利的部分。

游戏内嵌字体 Zhi Mang Xing 由 The ZhiMangXing Project Authors 制作，适用 [SIL Open Font License 1.1](game/ZhiMangXing-OFL.txt)。

## 资源说明

UE 自带的模板蓝图和其他 Epic 内容遵循 Epic 对应条款。角色及输入模板由启动脚本从本机引擎复制。扫描材质来自 Poly Haven，见[来源和文件校验](./JYBridge/验收记录/写实版/材质来源与校验.txt)。项目内的参考图、影片及其他第三方材料不因收录而另授 MIT 许可。

## 材质重建

15 号文件打开时默认显示布线。按 Z 选材质预览查看纹理。重建是可选步骤，请另开 Blender 实例，避免切换未保存的工程。在仓库根目录用 Blender 5.3 运行 `blender -b --python-exit-code 1 -P JYBridge/ArtWork/scan_blender.py`，脚本读取 14 号院落和 SourceArt/Scans 中的贴图与配方，输出到 JYBridge/Saved/RebuiltCourtyard.blend。安装 NumPy 后可用 `python JYBridge/ArtWork/materials.py` 生成基础纹理到 JYBridge/Saved/Grain。原件保留在 SourceArt/Grain。
