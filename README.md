# Epic Legions 2.0.0 · 史诗军团

Epic Legions is an offline Windows strategy game in Simplified Chinese. Tap a card to summon a soldier. Both armies move, attack, heal and lay siege automatically. The game has 48 recruits in eight companies, nine bosses and 48 campaign encounters across 32 native pixel-art battlefields.

![A parade assaults the Sky Court](evidence/flagship/R28-R28-spread-revel-2674.png)

## Play

Unzip the Windows package and run `EpicLegions.exe`. Keep the accompanying `licenses` directory. Click the six cards or press 1–6 to deploy. Change pages with Q/E, Tab, the wheel or the arrow keys. F1–F8 select companies and F toggles your saved lineup. Space pauses, Esc returns and F11 toggles fullscreen.

The first eight victories open both the harder mainland campaigns and a route through the islands, railway stations and the Sky Court. Every new victory through the 46th unlocks another recruit. The roster, training and quick lineup are shared across campaigns.

The current save pair lives at `%APPDATA%\EpicLegions\legions2-0.sav` and `legions2-1.sav`. If neither generation is valid, the game attempts to import the original `legions0.sav` and `legions1.sav` without writing to them. Back up the folder with the game closed. Avoid simultaneous instances using one profile.

[Player guide](docs/游玩说明.md) · [Development notes and evidence](docs/旗舰/迭代记录.md) · [Reference prompts](docs/旗舰/参考提示词.md) · [Third-party notices](licenses/README.md)

## Run and export

Use Godot 4.7.2 with its matching Windows x86-64 export template. Open `project.godot` and press F5. The GL Compatibility renderer draws to a 480 × 270 viewport with integer scaling. The embedded Windows export runs without the editor.

From the project root in PowerShell, adjust the editor path as needed.

```powershell
$godot = 'D:\tools\godot\4.7.2\Godot_v4.7.2-stable_win64_console.exe'
& $godot --headless --path . --import
& $godot --path .
New-Item -ItemType Directory -Force -Path build/EpicLegions | Out-Null
& $godot --headless --path . --export-release "Windows Desktop" build/EpicLegions/EpicLegions.exe
python -X utf8 -B tools/package.py win src hash
```

The optional packaging script uses Python 3.12 and the standard library. It writes to `交付/EpicLegions-2.0.0/`, checks ZIP integrity and compares each member with its input. The `--exe` argument can point at an export already in the versioned directory. Run the `hash` step after adding any accompanying local reports and media.

## Verification

```powershell
python -X utf8 -B tools/verify.py --godot $godot --render
& $godot --headless --path . --script tests/lineup.gd -- 8
& $godot --path . --audio-driver Dummy --max-fps 0 --resolution 960x540 --script tests/sight.gd
& $godot --headless --path . --script tests/balance.gd --quit -- 5 mixed counter casual random rookie guard bow basic rush magic giant wait cycle max
& $godot --headless --path . --script tests/balance.gd --quit -- 1 layout
& $godot --headless --path . --script tests/balance.gd --quit -- 100 stress
& ./tools/bench.ps1 -Size 1440x810 -Endurance
```

The full suite verifies the source art, music, battle rules, saves, old checkpoints, game screens and physical input at three window sizes. The art checks use Python 3.12, Pillow 12.2.0, NumPy 2.4.4 and FFmpeg 9. The sight test compares sprite coverage before foreground effects. Its combat fingerprints apply to this ruleset and Godot build. Test scenes use isolated save names. The opt-in executable benchmark uses a separate profile, clicks the menus and then injects crowded formations. Its endurance run lasts about 270 seconds.

## Demo

The recording script uses the actual scene with a separate endgame profile, fixed seeds and scripted summons. It skips to selected moments by advancing ordinary battle ticks. A preview writes stills under `build/review`. Recording uses the installed FFmpeg executable to encode native RGBA frames at an integer 4× scale. Godot Movie Maker provides the simultaneous stereo mix. Run these commands only to regenerate the capture.

```powershell
$encoder = (Get-Command ffmpeg).Source
& $godot --path . --resolution 480x270 --fixed-fps 60 --max-fps 0 --audio-driver Dummy --script tests/movie.gd -- --preview
& $godot --path . --resolution 480x270 --fixed-fps 60 --max-fps 0 --write-movie build/v2-recording.avi --script tests/movie.gd -- --encoder $encoder
& $encoder -n -i build/v2-color.mp4 -i build/v2-recording.avi -map 0:v:0 -map 1:a:0 -c:v copy -af "afade=t=in:d=0.08,afade=t=out:st=69.4:d=0.88" -shortest -c:a aac -b:a 256k -ar 48000 -movflags +faststart build/EpicLegions.mp4
```

## Assets and sources

The supplied assets are ready for import. Rebuilding the art or music is optional. Original character, stage and interface atlases have individual generators in `tools`. The score includes 14 compositions, with synchronized stems for selected battlefields. External samples and licenses are documented separately.

The optional FX rebuild uses Node.js 24.15.0. Run `node tools/bake_fx.mjs PATH_TO_PIXELFX` against the [pinned MIT tree](https://github.com/patch-gg/pixelfx/tree/a84159688af3ca37a4be05a0d422b94451b2e24e). The tool reads the upstream checkout and writes paired color and emission sheets and timing data. Reimport after changing assets. Design boards, tests, evidence, tooling and documents are excluded from the executable.

Historical 1.0.0 notes cover the [battle design](docs/平衡.md), [actors](docs/角色.md), [landscape](docs/场景.md), [early boards](docs/concepts/README.md) and [research](docs/研究与复用.md). The current game rules are in [the roster](game/roster.gd), [the simulation](game/battle.gd) and [the player profile](game/profile.gd).
