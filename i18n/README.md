# Hypnagogia: Boundless Dreams | 多语言补丁

这是 Windows Steam 版的非官方语言补丁。正式版游戏需自行从 [Steam](https://store.steampowered.com/app/1665500/) 取得，补丁不含游戏本体、录音或音乐。官方支持英语，英语菜单项只移除本补丁、不另行改写英文。

- 原有简体中文（v0.4.4）完整保留，可以继续用[独立汉化包](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases/tag/Chinese-v0.4.4)。
- **新增语言是测试翻译，仅提供大致翻译。** 游戏对白从现有简体中文文本转译；界面有可用原键时也对照英文。凡已收入发布包的语言都列在随包菜单和清单里。问题请在 [Issues](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/issues) 提交。
- 仍是同一个安装包、同一个 BAT，不需要为各语言分别下载。
- 七个菜单选项：0 English（还原原版 DLL）、1 简体中文（原版补丁）、2 繁體中文、3 日本語、4 한국어、5 Русский、6 Español。

[繁體中文](#繁體中文補丁) · [日本語](#日本語パッチ) · [한국어](#한국어-패치) · [Русский](#русский-патч) · [Español](#parche-en-español) · [English](#english)

![准确字体与字形的局部测试，不是游戏截图](font-qa.png)


## 安装、切换、还原

1. 退出游戏，从 [Releases](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/releases) 下载多语言 ZIP，完整解压到游戏目录之外。
2. 双击 **DreamLanguages.bat**，按屏幕上的数字选择语言，然后选择包含 `Hypnagogia Boundless Dreams.exe` 的文件夹。不要选 `_Data` 子目录。
3. 看到安装成功后，从 Steam 启动游戏。F8 开关环境声音提示。
4. 改语言时退出游戏，再运行同一个 BAT。原版 DLL 和之前安装的语言会另行保留；不要删除 `DreamCN-backup`。选 0 可还原原版 DLL。若装过 v0.3 等直接替换资源的旧版补丁，还需使用 Steam 的「验证游戏文件的完整性」还原旧资源。

安装器会校验支持的原版 DLL、已有备份和安装记录。若游戏更新、目录选错或有其他模组改过相同 DLL，会停止而不是强制覆盖。无需安装字体或编程环境，需系统自带的 Windows PowerShell 5.1 和 .NET Framework 4.x 编译器。

## 翻译覆盖与限制

涵盖仓库中的对白分支、过场、任务提示、设置、梦境日记、开发手记、图鉴、存档动画、按键图覆盖文字，以及 17 种已有环境声音提示。声音提示只标识声源，不臆造听不清的对白。场景贴图、视频帧内文字不包含在此版本；没有原始资源不能宣称全图汉化。新增语言未在正版完整游戏中实玩，不将模拟界面或原版图冒充游戏截图。

提交问题时请带上语言、关卡、触发动作、分辨率和截图。若安装失败，可提供屏幕中 DLL 的 SHA256，不必提供个人目录名。

## 本地构建与验证

- 从 `Chinese-v0.4.4` 标签提取源码目录（例如 `git archive Chinese-v0.4.4 | tar -x -C base`），下载对应正式 ZIP（作为原中文与字体基线）。
- 繁中、日语、俄语、西语沿用小赖字体；韩语使用 [Galmuri11 v2.40.4](https://github.com/quiple/galmuri/releases/tag/v2.40.4)，SIL OFL 1.1。构建时用同目录的 `extract_ko_font.py` 校验并取得韩文字体；字体许可随 ZIP 附带。
- 使用 Python 3.10+ 及 FontTools 运行 `python i18n/build_release.py --base base --baseline-zip DreamCN-v0.4.4.zip --locales i18n/locales --include <审完的语言标记> --out DreamLanguages.zip --readme i18n/INSTALL.txt`。
- 先验证原中文文件逐字节不变、对话选项和跳转标签、UI 键顺序、字形覆盖及 ZIP 检查，再通过单 BAT 菜单在模拟目录跑安装、切换、重复安装、还原和拒绝损坏包。模拟检查与正版实测是两回事。
- 文本 UTF-8。只改对白的可见内容，保留脚本用的说话人标识、控制标记和分支次序。 `Overlay.tsv` 的 `name.` 行只处理显示名，不改脚本标识。

---


## 繁體中文補丁

Windows Steam 版的繁體中文測試翻譯，包含對話、選項、介面與原補丁的環境音提示。完整解壓後執行 `DreamLanguages.bat`，輸入繁體中文對應的數字，再選擇遊戲資料夾。若有錯譯或顯示問題，歡迎回報。

## 日本語パッチ

Windows Steam 版向けの試験翻訳です。ZIP をすべて展開して `DreamLanguages.bat` を実行し、メニューの「日本語」の番号を入力してゲームのフォルダーを選んでください。誤訳や表示の不具合は Issues でお知らせください。

## 한국어 패치

Windows Steam판용 시험 번역입니다. ZIP을 모두 풀고 `DreamLanguages.bat`를 실행하세요. 메뉴에서 한국어 번호를 입력한 뒤 게임 폴더를 고르면 됩니다. 번역이나 표시 문제가 있다면 Issues에 알려 주세요.

## Русский патч

Пробный русский перевод для версии Steam на Windows. Полностью распакуйте ZIP, запустите `DreamLanguages.bat`, введите номер русского языка и выберите папку с игрой. Об ошибках перевода или отображения сообщайте в Issues.

## Parche en español

Traducción de prueba al español para Steam en Windows. Descomprime el ZIP completo, abre `DreamLanguages.bat`, indica el número del español y selecciona la carpeta del juego. Si detectas un fallo de texto o de visualización, cuéntanoslo en Issues.

## English

Community multilingual patch for the Windows Steam release of **Hypnagogia: Boundless Dreams**. The existing Simplified Chinese v0.4.4 data is unchanged. Added languages are experimental translations, primarily based on the project's Chinese text. Please report awkward or missing lines in [Issues](https://github.com/QianLieXian/Hypnagogia-Boundless-Dreams-chinese/issues).

Extract the entire ZIP outside the game directory, quit the game, and run **DreamLanguages.bat**. Type a language number and select the folder containing the game's EXE. Launch from Steam; F8 toggles ambient sound captions. Run the same BAT to switch back. Option 0 restores original DLLs; verify game files through Steam if you installed a legacy patch that also replaced Unity assets.

No full game or music is included. Available dialogue and interface assets, control-label overlays, and existing sound captions are covered; text baked into some textures or videos remains original. Static and synthetic installer verification does not substitute for a full playthrough.
