# Epic Legions · 第三方资源

发行包的引擎、字体、像素特效和音频各自按下列原始条款提供。请随游戏保留完整的 licenses 目录。该清单没有为项目新创作的代码或美术另行授予开源授权。

| 分类 | 来源与版本 | 使用方式与条款 |
|---|---|---|
| 引擎 | [Godot Engine](https://godotengine.org/license/) 4.7.2 stable ed1daf0bf，Windows x86-64 与 Web 单线程官方 release 模板 | MIT，保留版权和许可文本。[引擎许可](Godot-LICENSE.txt) 和 [引擎第三方声明](Godot-THIRDPARTY.txt) 由同版 Engine API 导出。 |
| 像素特效 | [Patch / PixelFX](https://github.com/patch-gg/pixelfx/tree/a84159688af3ca37a4be05a0d422b94451b2e24e) 0.3.0。本地来源为 FX-Rush/third_party/pixelfx 的锁定副本 | [MIT](PixelFX-LICENSE.txt) 允许修改及分发，保留 [上游声明](PixelFX-NOTICE.md) 中 Patch、Hugo Duprez / Sprite Fusion 和 Hollow Crown 的归属信息。只输出选用的特效帧，不发放示例角色、脚本包、画廊或 Patch Pixel 字体。 |
| 字体 | [TakWolf / Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font/releases/tag/2026.10.16)，10px 比例简体，原文件 fusion-pixel-10px-proportional-zh_hans.otf.woff2 | FX-Rush/public/fonts/fusion-pixel 内的原始 WOFF2 随游戏使用，未修改或重命名。遵循 [SIL OFL 1.1](Fusion-OFL.txt) 及 [组件声明](Fusion-components/)，允许随应用分发，不能单独售卖字体。 |
| 战斗音效 | [Freesound 文件、作者、单项链接和许可](Freesound.md) | 从 FX-Rush/public/audio/sfx 选用 16 段单独列为 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 的处理版 MP3，保留归属清单。CC0 允许修改及商业使用。没有带入该项目自己的配乐、游戏代码、图像或非 CC0 音效。 |

## 3.0.0 核对记录

- 2026-12-31 逐一访问了 16 条 Freesound 作品页，检查作者路径、作品编号和 CC0 链接，包括 [Electricity.wav](https://freesound.org/people/danielpodlovics/sounds/530356/)。[核对记录](Freesound-verification.tsv) 中的 SHA-256 对应本游戏的处理版。来源归属沿用处理版署名表，未将压缩过的文件当作原始录音。
- PixelFX 的 LICENSE 和 NOTICE.md 与表中固定提交的 Git 对象完全一致。Fusion Pixel 的字体、OFL 及三个组件声明均与官方 2026.10.16 WOFF2 压缩包中的原文件逐字节一致。
- Godot 及其依赖的声明随 Windows 游戏和 Web 导出目录提供。详见 [Godot 的发行说明](https://godotengine.org/license/)。项目原作另见发行目录中的 LICENSE。

## PixelFX 选用范围

工具 tools/bake_fx.mjs 直接调用上游 loadEffect、renderFrames、encodePNG。每项按画面规格计算取样网格和原点，截取关键时段并将颜色与光照分开排布。项目运行时由 Godot 对发光帧进行加法合成。

| 图集 | 上游效果 |
|---|---|
| cut、red | melee/sword-slash 两套色板 |
| lance | melee/thrust |
| hit、block | impacts/hit-spark、impacts/shield-block |
| land、slam | impacts/heavy-landing、impacts/ground-slam |
| bolt | lightning/lightning-strike |
| burst、ruin、dust | explosions/small-explosion、explosions/big-explosion、explosions/dirt-explosion |
| heal、gate | holy/heal-aoe、arcane/magic-circle-cast |
| poof、spark | spawn/poof、pickups/collect-burst |
| fire、torch、frost | fire/fireball、fire/torch、ice/ice-shatter |
| shard、claw、leaf | ice/ice-lance、melee/claw-swipe、nature/leaf-storm |
| breath、parry、crack | fire/fire-breath、impacts/parry、impacts/blunt-hit |
| shell、powder、zap | holy/divine-shield、explosions/grenade、lightning/zap-hit |
| splash、plume | water/splash、water/geyser |

## 本项目制作

场景、城堡、角色、头像、应用图标、中文字标、UI 与交互动画由工程内的点阵、调色板和动作表构建。主菜单乐曲 banner，13 首战场音乐 march、mist、eclipse、sails、clock、local、letters、orbit、zephyr、gambit、silk、belfry、regalia 以及战鼓和顺风声部，来自 tools/music.py、score.py、rail_score.py 和 wind_score.py 的原创谱面。六组环境声 wind、surf、rain、heights、furnace、turbines 和所有 WAV 短音均由这些工具及 tools/soundscape.py 合成，包含此次新增的 buckler、crackle、timbers、wings、muster 和 fanfare。工具用到的 Pillow、NumPy、Node.js、FFmpeg 只在制作时使用，均未随发行包安装或打包。AI 设计板用于概念比较。3.0.0 包内的游戏像素图由项目工具绘制，游戏运行时无需 AI 服务。
