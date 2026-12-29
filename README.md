# Hypnagogia: Boundless Dreams｜无限之梦 · 简体中文补丁

<img width="460" height="215" alt="header" src="https://github.com/user-attachments/assets/45a7bd54-aa01-4d53-b3dc-6fabb43e6015" />

## v0.4.4 正式版 · Steam Windows 64 位

**[下载 DreamCN-v0.4.4.zip](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases/download/Chinese-v0.4.4/DreamCN-v0.4.4.zip)**　·　[发布说明](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases/tag/Chinese-v0.4.4)　·　[校验文件](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases/download/Chinese-v0.4.4/SHA256SUMS.txt)　·　[反馈问题](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/issues)

请下载上面的 ZIP，内含安装和还原脚本。内置 [小赖字体 Xiaolai v3.126](https://github.com/lxgw/kose-font/releases/tag/v3.126)，无需安装系统字体。

无需下载整包或替换 data.unity3d。首次安装可以直接用 Steam 游戏目录，不必先装旧版汉化。

## 安装与还原

1. 退出游戏。把 ZIP **完整解压到游戏目录外**，不要直接在压缩软件里运行。
2. 双击 **DreamCN.bat**，选择含有 Hypnagogia Boundless Dreams.exe 的目录。不要选择名称以 _Data 结尾的子目录。
3. 出现 DreamCN installed 后，从 Steam 启动。按 **F8** 开关环境声音提示。
4. 需要卸载时，退出游戏，双击 **Restore.bat**，选择同一目录。从 v0.4.1、v0.4.2 或 v0.4.3 升级时直接运行新版 DreamCN.bat，保留原安装记录和 DreamCN-backup。

脚本会核对两个 DLL 的 SHA-256，备份到游戏数据目录的 DreamCN-backup，再在本机编译并写入补丁。若游戏版本不同或已装其他修改这两个 DLL 的模组，安装会中止。请勿强制覆盖。还原会保留带日期的备份和停用文件。旧版资源包会保持原状。

## v0.4.4 操作提示和存档动画

- 调整冲刺提示的文字位置，避开 Shift 和 LB 图标。将左下角逐字动画 Saving... 改为“存档中…”，保留宝石和跳动的省略号。未改动游戏保存逻辑。
- 已在 1920×1080 游戏副本中截图核对两处提示。升级前请保留 DreamCN-backup，退出游戏并运行新版 DreamCN.bat。

## v0.4.3 安装修复

- 修复旧版玩家升级时第 30 行提示 Unsupported build or already patched 的问题。已实测从 v0.4.1 直接升级。旧汉化保留在游戏数据目录下的 DreamCN-previous-* 中。
- 重复运行会检查安装记录和资源。
- 如果备份缺失、安装记录不一致或游戏版本不同，安装器会停止。请反馈窗口中的两个 DLL 名和 SHA256，路径里的用户名可以遮住。不要删除备份。

## v0.4.2 游戏内更新

- **对白与任务**　相较 v0.3，共修改 13 份文本中的 276 行，重写学校的物品交互、冰雪世界孩子们的对话和部分水下问答。修复水下第二次告别跳错分支、幽宅两组进门选择重名的问题。过场播放和跳过共用同一套外置对白。
- **菜单与图鉴**　补入 293 条显示映射，涵盖片头提醒、设置、章节标题、拾取提示、角色名称、图鉴、梦境日记与开发手记。操作图保留原手柄和键位，运行时叠加八个中文标签。
- **字幕修复**　片头、对白、角色名与选项使用小赖字体。渲染前校正文字材质和字形贴图，修复蓝色对话框里只显示零碎笔画的问题。首次进入游戏时会预加载字形。
- **声音提示**　为 17 个声音资源匹配中文提示，包括孩子哭声、低语和无线电交谈声。这里只标识声音来源，未补写无法辨认的台词。短音效或一次性播放的声音可能不会触发。

## 兼容性与验证

需要 Windows PowerShell 5.1、系统自带的 .NET Framework 4.x 编译器。依赖 Mono.Cecil 0.11.6 已随包附带，许可见 [Mono.Cecil.LICENSE.txt](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/blob/Chinese-v0.4.4/Mono.Cecil.LICENSE.txt)。小赖字体以 SIL OFL 1.1 授权，字体文件和 OFL.txt 随包附带。

测试使用本机已装旧汉化资源的 Steam 版副本（Unity 2020.1.10f1）。检查了 26 个文本资源、573 个选择项和 640 个跳转的目标与顺序。进行了游戏启动、模拟片头空格分支、小赖字体加字、BAT 安装和还原测试。在游戏副本中截图核对了片头、首次蓝框对白和三个选项。小赖字体预载 2473 个字符，未报告缺字。压力测试和窗口化测试日志有 Unity JobTempAlloc 临时内存超时警告，尚未确认是否影响长时间运行。全新英文资源、全剧情分支、所有分辨率及声音触发尚未逐一实玩。部分场景贴图和视频内文字保留原文，旧动态字体的特殊字符也可能需要进一步适配。

遇到问题时，请附上关卡、触发动作、游戏分辨率和截图。闪退请附上日志中出现异常的位置。日志通常在以下目录。

    %USERPROFILE%\AppData\LocalLow\Raptorsoft\Hypnagogia_ Boundless Dreams\Player.log

## 译文维护

- 从源码构建时，请将小赖 v3.126 原版 Xiaolai-Regular.ttf 放到 DreamCN.bat 同一目录。正式版 ZIP 已包含字体。
- ZIP 中的 TextAsset 文件夹包含对白。请保留方括号指令、编号和脚本使用的角色名。
- ZIP 中的 Interface.tsv 保存界面译文，以制表符分隔匹配键和译文。
- [历史版本 v0.3](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases/tag/Chinese-v0.3) 使用不同的资源包方案。旧版曾使用 [小赖字体](https://github.com/lxgw/kose-font)，感谢 lxgw。tools 里的 v0.2 重建脚本仅供维护旧版。



![多语言字体字形测试，非游戏实机截图](i18n/font-qa.png)
