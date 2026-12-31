<p align="center">
  <img src="docs/3.0/screens/title.png" alt="Epic Legions in the light of a solar eclipse" width="960">
</p>

# Epic Legions · 史诗军团

**Raise a shield wall. Wait for the wind. Send in the phoenix.**

A single-player pixel strategy game in Simplified Chinese. You decide who joins the battle and when. Soldiers advance, target enemies, cast spells and pull down the opposing gate on their own. Every coin spent protecting a battered line delays the next heavy hitter.

[Windows x64](https://github.com/seiya058904/EpicLegions/releases/download/v3.0.0/EpicLegions-3.0.0-Windows-x64.zip) · [Play in your browser](https://seiya058904.github.io/EpicLegions/) · [Gameplay film](https://github.com/seiya058904/EpicLegions/releases/download/v3.0.0/EpicLegions-3.0.0-Gameplay.mp4) · [中文游玩指南](docs/游玩说明.md) · [Checksums and source](https://github.com/seiya058904/EpicLegions/releases/tag/v3.0.0)

## From the mainland to the Sky Court

| [![Campaign map and boss intelligence](docs/3.0/screens/map.png)](docs/3.0/screens/map.png) | [![The koi lantern in the company ledger](docs/3.0/screens/koi.png)](docs/3.0/screens/koi.png) |
|:---:|:---:|
| Scout each defence before choosing a squad | Train 48 recruits across eight companies |
| [![Eclipse over the final fortress](docs/3.0/screens/volley-b.png)](docs/3.0/screens/volley-b.png) | [![The islands and an armed turtle](docs/3.0/screens/bloom.png)](docs/3.0/screens/bloom.png) |
| Break the king’s guard between swings | Send cavalry clear of the rising springs |
| [![An encounter at the galactic terminal](docs/3.0/screens/orbits.png)](docs/3.0/screens/orbits.png) | [![The parade on the Sky Court bridge](docs/3.0/screens/parade.png)](docs/3.0/screens/parade.png) |
| Hold the line until the next train arrives | Time your flyers to ride the tailwind |

Win the first eight encounters to open two routes. Return to tougher mainland sieges or sail to the islands and take the celestial railway. Six chapters cover **48 battles, 32 battlefields and nine bosses**. Your recruits, medals and favourite six travel with you. Aim for three stars by beating the local time target with at least 65% of your gate intact.

These are in-engine frames at the original **480 × 270** resolution. The game magnifies each pixel by a whole number. Black bars at some window sizes are intentional.

## Start a campaign

Extract the entire Windows archive, keep the notices alongside the game and run `EpicLegions.exe`. No account or internet connection is needed on Windows. The unsigned x64 build uses the GL Compatibility renderer and needs OpenGL 3.3 support. To verify a download in PowerShell, compare `Get-FileHash .\EpicLegions-3.0.0-Windows-x64.zip` with the matching entry in [SHA256SUMS.txt](https://github.com/seiya058904/EpicLegions/releases/download/v3.0.0/SHA256SUMS.txt).

Choose **踏上征途** to begin. Try a shield guard followed by an archer. Reinforce the front before saving up for a siege unit. A red bar on a card means you need more gold. An hourglass counts down until the next deployment.

| Action | Controls |
| --- | --- |
| Deploy or choose a formation slot | Click a card or press **1–6** |
| Change companies | **Q / E**, arrows, mouse wheel or **Tab / Shift+Tab** |
| Jump to a company | **F1–F8** or click the company name in battle |
| Toggle your saved squad | **F** after setting up a squad in camp |
| Confirm, pause or go back | **Enter**, **Space**, **Esc** |
| Toggle fullscreen | **F11** or the settings menu |

Use the settings panel to adjust music, sound effects and camera shake with bright flashes. In a browser, click or tap to start the audio. Use the on-screen buttons if the browser reserves a key. A landscape display, WebGL 2 and local storage are recommended.

### Keep your progress

Close the game and back up **%APPDATA%\EpicLegions** before an upgrade. Windows alternates between `legions3-0.sav` and `legions3-1.sav`. If neither is valid, it looks for the 2.x pair and then the 1.x pair. Those earlier files are read-only migration sources. Avoid opening the same campaign in two windows. Browser data is separate, tied to the site and browser profile, and can be lost when site data is cleared. Pause and save before closing.

## Build from source

Open [project.godot](project.godot) in **Godot 4.7.2 Standard** and press **F5**. The art and score are included. For exports, install the matching Godot templates. Put the editor on your PATH as `godot`, or replace that command with the editor path. Run these commands in PowerShell from the repository root.

```powershell
godot --headless --path . --import
New-Item -ItemType Directory -Force -Path build/EpicLegions,build/web | Out-Null
godot --headless --path . --export-release "Windows Desktop" build/EpicLegions/EpicLegions.exe
godot --headless --path . --export-release Web build/web/index.html
python -X utf8 -B tools/package.py win src
```

Packaging uses Python 3.12 or later. Serve the single-threaded Web build over HTTP, for example with `python -m http.server 8060 --bind 127.0.0.1 --directory build/web`, then open [localhost:8060](http://127.0.0.1:8060/).

### Reproduce the checks

- [GitHub Actions](https://github.com/seiya058904/EpicLegions/actions/workflows/ci.yml) checks source membership, audio hashes, packed sprites, game rules and a fresh campaign, then builds Windows and Web. The tagged build supplies GitHub Pages.
- Run `python -X utf8 -B tools/verify.py --godot godot --engine-only` after import for local engine checks. The optional `--render` suite opens real windows and covers three additional input sizes. Leaving off `--engine-only` also checks the art and sound generators with Pillow and NumPy.
- On Windows, `./tools/bench.ps1 -Name capped` exercises a private test profile. Add `-Unlimited` for a throughput sample or `-Duration endurance` for the longer stress run. The default uses WASAPI.
- The optional PixelFX rebuild uses Node.js 24.15.0 and `node tools/bake_fx.mjs PATH_TO_PIXELFX` with the [pinned MIT source](https://github.com/patch-gg/pixelfx/tree/a84159688af3ca37a4be05a0d422b94451b2e24e). Reimport after changing assets.

## Credits and history

Original game content is available for personal play and private builds under the [project terms](LICENSE). The game uses Godot, Fusion Pixel, PixelFX and sixteen CC0 recordings. See [third-party notices](licenses/README.md) and the [recording register](licenses/Freesound-verification.tsv).

[Rules](game/battle.gd) · [Roster](game/roster.gd) · [Save format](game/profile.gd) · [2.0 development journal](docs/旗舰/迭代记录.md) · [2.0 reference studies](docs/旗舰/参考提示词.md) · [First-edition art studies](docs/concepts/README.md)
