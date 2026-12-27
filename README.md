# Hypnagogia: Boundless Dreams｜无限之梦 · 简体中文补丁

<img width="460" height="215" alt="header" src="https://github.com/user-attachments/assets/45a7bd54-aa01-4d53-b3dc-6fabb43e6015" />

## v0.4.1 正式版 · Steam Windows 64 位

**[下载 DreamCN-v0.4.1.zip](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases/download/Chinese-v0.4.1/DreamCN-v0.4.1.zip)**　·　[发布说明](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases/tag/Chinese-v0.4.1)　·　[校验文件](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases/download/Chinese-v0.4.1/SHA256SUMS.txt)　·　[反馈问题](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/issues)

请下载上面的 ZIP，内含安装和还原脚本。已安装 v0.4.1 测试版的玩家无需重装，程序与译文相同。

无需下载整包或替换 data.unity3d。首次安装可以直接用 Steam 游戏目录，不必先装旧版汉化。

## 安装与还原

1. 退出游戏。把 ZIP **完整解压到游戏目录外**，不要直接在压缩软件里运行。
2. 双击 **DreamCN.bat**，选择含有 Hypnagogia Boundless Dreams.exe 的目录。不要选择名称以 _Data 结尾的子目录。
3. 出现 DreamCN installed 后，从 Steam 启动。按 **F8** 开关环境声音提示。
4. 需要卸载时，退出游戏，双击 **Restore.bat**，选择同一目录。已安装 v0.4 早期测试版的玩家，请先用旧版 Restore.bat 还原，再装新版。

脚本会核对两个 DLL 的 SHA-256，备份到游戏数据目录的 DreamCN-backup，再在本机编译并写入补丁。若游戏版本不同或已装其他修改这两个 DLL 的模组，安装会中止。请勿强制覆盖。还原会保留带日期的备份和停用文件。旧版资源包会保持原状。

## v0.4.1 更新内容

- **对白与任务**　校订 12 份文本中的 196 行，重写学校的物品交互、冰雪世界孩子们的对话和部分水下问答。修复水下第二次告别跳错分支、幽宅两组进门选择重名的问题。过场播放和跳过共用同一套外置对白。
- **菜单与图鉴**　补入 288 条显示映射，涵盖片头提醒、设置、章节标题、拾取提示、角色名称、图鉴、梦境日记与开发手记。操作图保留原手柄和键位，运行时叠加八个中文标签。
- **字体**　独立生成中文字形图集，避开旧资源包动态写入时的崩溃。正文使用微软雅黑，手写风格优先用楷体，像素界面用低分辨率黑体配合点采样。缺少可选字体时回退到微软雅黑。仅在显示时去掉太空关角色名上五种不受支持的组合符号。
- **声音提示**　为 17 个声音资源匹配中文提示，包括孩子哭声、低语和无线电交谈声。这里只标识声音来源，未补写无法辨认的台词。短音效或一次性播放的声音可能不会触发。

## 兼容性与验证

需要 Windows PowerShell 5.1、系统自带的 .NET Framework 4.x 编译器和微软雅黑。依赖 Mono.Cecil 0.11.6 已随包附带，许可见 [Mono.Cecil.LICENSE.txt](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/blob/Chinese-v0.4.1/Mono.Cecil.LICENSE.txt)。补丁不分发游戏程序、系统字体或存档。

测试使用本机已装旧汉化资源的 Steam 版副本（Unity 2020.1.10f1）。检查了 26 个文本资源、573 个选择项和 640 个跳转的目标与顺序。进行了游戏启动、模拟片头空格分支、三套字体加字、BAT 安装和还原测试。片头和主菜单测试未报告文本溢出。压力测试和窗口化测试日志有 Unity JobTempAlloc 临时内存超时警告，尚未确认是否影响长时间运行。全新英文资源、全剧情分支、所有分辨率及声音触发尚未逐一实玩。部分场景贴图和视频内文字保留原文，旧动态字体的特殊字符也可能需要进一步适配。

遇到问题时，请附上关卡、触发动作、游戏分辨率和截图。闪退请附上日志中出现异常的位置。日志通常在以下目录。

    %USERPROFILE%\AppData\LocalLow\Raptorsoft\Hypnagogia_ Boundless Dreams\Player.log

## 译文维护

- [TextAsset](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/tree/Chinese-v0.4.1/TextAsset) 中的方括号指令、事件编号、换行标记及角色脚本名参与剧情逻辑，编辑时请保留。修改后可将对应 TXT 复制到已安装的 DreamCN 文件夹，重新启动游戏。
- [Interface.tsv](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/blob/Chinese-v0.4.1/Interface.tsv) 每行由匹配键和译文组成，以制表符分隔。较长的原文使用规范化后的 SHA-256 作为匹配键。手写换行使用 \n。
- [历史版本 v0.3](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases/tag/Chinese-v0.3) 使用不同的资源包方案。旧版曾使用 [小赖字体](https://github.com/lxgw/kose-font)，感谢 lxgw。tools 里的 v0.2 重建脚本仅供维护旧版。
