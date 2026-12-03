# 男生同学桌宠

小薛同学桌宠项目中的另一位桌面伙伴。1.0.7 以确认后的男生形象重新制作全部动作，让脸型与配色更柔和，保留自然短发和正常四肢比例；女生继续使用原版 Q 版 1.0.5。保留蓬松短发、银色黑上框眼镜、蓝灰外套，搭配奶油白内搭、米白浅灰低帮鞋。睡觉采用坐着抱浅灰枕头打盹的姿势。

![男生版动作总览](images/boy-actions.png)

## 下载与安装

Windows 10/11 x64，无需安装 Python。当前版本 **1.0.7**，发布标签为 `boy-v1.0.7`。

| 下载 | 使用方式 |
|---|---|
| [EXE 安装包](https://github.com/yyt-serendipity/xiaoxue-pet/releases/download/boy-v1.0.7/BoyCompanionPet-1.0.7-Setup.exe) | 支持自定义目录，例如 `D:\Apps\BoyCompanionPet` |
| [免安装 ZIP](https://github.com/yyt-serendipity/xiaoxue-pet/releases/download/boy-v1.0.7/BoyCompanionPet-1.0.7-Windows-x64.zip) | 完整解压，运行 `BoyCompanionPet.exe`，保留 `_internal` |
| [男生版完整源码](https://github.com/yyt-serendipity/xiaoxue-pet/releases/download/boy-v1.0.7/BoyCompanionPet-1.0.7-Source.zip) | 包含男生版代码、人物素材、动画预览、测试及构建脚本 |
| [全部附件与校验值](https://github.com/yyt-serendipity/xiaoxue-pet/releases/tag/boy-v1.0.7) | `SHA256SUMS.txt`、安装验证报告与使用说明 |

仓库根目录代码仍对应小薛同学女生版。开发男生版请下载上面的 **BoyCompanionPet 源码附件**；GitHub 自动生成的 Source code 压缩包对应仓库本身。

![男生版安装器](images/boy-installer.png)

## 陪伴与动作

- 双击打开快捷动作，进入小屋可选择挥手、喝水、看书、三种比心、坐着、睡觉等陪伴动作。
- 看书默认专注 30 分钟，支持喝水、走动、休息眼睛提醒。
- 默认动作速度为舒缓 0.75×；已有设置会保留，可在设置中选择舒缓档。
- 支持全屏、游戏、会议等场景自动避让，也可手动隐藏。
- 普通陪伴不需要 API Key，可选文字聊天使用自己的 DeepSeek Key。

![男生版陪伴页](images/boy-companion-panel.png)

采用完整人物帧与轻微整体运动；部分中间帧仍可能有重影，看书、睡觉等姿势不代表都有连续原画。源码中附动画与速度对比页，解压后在本机打开 HTML 即可查看。

<p><img src="images/boy-wave.png" width="240" alt="新版男生舒缓挥手"><img src="images/boy-heart.png" width="240" alt="新版男生胸前比心"></p>

以上为当前 Qt 控件的离屏动画采样。

## 与女生版共存

男生版应用 ID 为 `BoyCompanionPet`，设置保存在 `%LOCALAPPDATA%\BoyCompanionPet`；女生版使用 `XiaoxuePet`，两者设置独立。升级男生版前先退出正在运行的旧版本。

只运行需要的版本即可；同时启动两版会各自产生资源占用。男生版使用小、中、大三档素材，按需读取相邻两帧，混合缓存上限 2 MiB；这不等于整个进程内存。

## 验证与来源

本次发布重新运行了 41 项测试，并验证安装包提取、自定义路径、升级、卸载和冻结程序启动。附件含校验值及报告；安装包未签名。

发布内容不包含输入真人照片、个人配置或 API Key。许可证及上游致谢见源码中的 `LICENSE` 和 `THIRD_PARTY_NOTICES.md`。

想制作其他人物，可使用本项目的 [照片桌宠 skill](PHOTO_SKILL.md)。
