"""Run the actual Godot scene checks and reject partial runs, even on exit code zero."""
from argparse import ArgumentParser
import csv
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LOCAL = r'D:\tools\godot\4.7.2\Godot_v4.7.2-stable_win64_console.exe'
SUITE = {
    'fast-exit': ('tests/fast_exit.gd', 'Close requests=2 checkpoints=1 orders=1 driver='),
    'scouts': ('tests/scouts.gd',r'Scouting stages=48 .* errors=0'),
    'packing': ('tests/packing.gd', 'Packing checks=11225 errors=0'),
    'band': ('tests/band.gd', r'Ensemble checks=\d+ errors=0'),
    'plumes': ('tests/plumes.gd',r'Plume pixels=\d+ .* errors=0'),
    'siege': ('tests/siege.gd', r'Siege checks=\d+ errors=0'),
    'motion': ('tests/motion.gd', r'Motion checks=\d+ errors=0'),
    'lineup': ('tests/lineup.gd', 'Lineup errors=0'),
    'sight': ('tests/sight.gd', r'Sight checks=\d+ errors=0'),
    'legacy': ('tests/legacy.gd', 'Legacy checks failures=0'),
    'clouds': ('tests/clouds.gd', r'High road checks=\d+ errors=0'),
    'rail': ('tests/railway.gd', r'Railway checks=\d+ errors=0'),
    'voyage': ('tests/voyage.gd', r'Voyage checks=\d+ errors=0'),
    'squad': ('tests/squad.gd', r'Squad checks=\d+ errors=0'),
    'training': ('tests/promotion.gd', r'Training checks=\d+ errors=0'),
    'grove': ('tests/grove.gd', r'Grove checks=\d+ errors=0'),
    'amber': ('tests/amber.gd', r'Amber checks=\d+ errors=0'),
    'revel': ('tests/revel.gd', r'Revel checks=\d+ errors=0'),
    'court': ('tests/sky.gd', r'Court checks=\d+ errors=0'),
    'steam': ('tests/steam.gd', r'Steam checks=\d+ errors=0'),
    'skyguards': ('tests/high_guards.gd', r'Sky guard checks=\d+ errors=0'),
    'stars': ('tests/rail_guards.gd', r'Star guard checks=\d+ errors=0'),
    'guardians': ('tests/guardians.gd', r'Guardians checks=\d+ errors=0'),
    'tide': ('tests/tide.gd', 'Tide checks=\\d+ errors=0'),
    'parade': ('tests/parade.gd', r'Parade checks=\d+ errors=0'),
    'company': ('tests/company.gd', 'Company checks=\\d+ errors=0'),
    'rollback': ('tests/rollback.gd',r'Recovery checks=\d+ errors=0'),
    'profile': ('tests/profile_test.gd', 'Profile checks=\\d+ errors=0'),
    'flow': ('tests/flow.gd', 'FLOW checks=\\d+ failures=0'),
    'scenery': ('art/land/proof/draw_check.gd', 'Landscape draw paths OK'),
    'skyline': ('tests/skyline.gd', r'Skyline checks=\d+ errors=0'),
    'intro': ('tests/overture.gd', r'Overture scenes=\d+ checks=\d+ errors=0'),
    'plates': ('tests/plates.gd', r'Plate checks=\d+ errors=0'),
    'frames': ('tests/shots.gd', 'Capture failures=0'),
    'input': ('tests/package_probe.gd', 'issues=0'),
}


def check_release_inputs():
    with (ROOT/'licenses/Freesound-verification.tsv').open(encoding='utf-8') as table:
        rows = list(csv.DictReader(table, delimiter='\t'))
    if len({x['id'] for x in rows}) != 16 or len(rows) != 16:
        raise SystemExit('Check the register of CC0 recordings')
    for row in rows:
        sound = ROOT/'audio'/row['file']
        if (not row['license_url'].endswith('/publicdomain/zero/1.0/')
                or row['source'] != f"https://freesound.org/people/{row['creator']}/sounds/{row['id']}/"
                or hashlib.sha256(sound.read_bytes()).hexdigest() != row['game_file_sha256']):
            raise SystemExit('Incorrect audio credit or payload for ' + row['file'])
    version = re.search(r'^config/version="([0-9.]+)"', (ROOT/'project.godot').read_text(encoding='utf-8'), re.M)[1]
    presets = (ROOT/'export_presets.cfg').read_text(encoding='utf-8')
    for key in ['file_version','product_version']:
        if f'application/{key}="{version}.0"' not in presets:
            raise SystemExit('Mismatched executable ' + key)
    if os.getenv('GITHUB_REF_TYPE') == 'tag' and os.getenv('GITHUB_REF_NAME') != 'v'+version:
        raise SystemExit('Tag and game version do not match')
    print('Verified', len(rows), 'CC0 payloads and release',version)


def check_event_paths():
    # Godot accepts a case hidden behind a comma-separated match arm.
    # Check the shared dispatch points before a spell can steal another's sound or art.
    for name in ('effects', 'sound'):
        src = (ROOT/'game'/(name+'.gd')).read_text(encoding='utf-8')
        body = src.split('\nfunc event(',1)[1].split('\nfunc ',1)[0]
        body = body.split('match e.type:',1)[1].replace('\\\n', '')
        known = set()
        for arm in re.findall(r'^\t\t("[^:\n]+):',body,re.M):
            for action in re.findall(r'"(\w+)"',arm):
                if action in known:
                    raise SystemExit(f'duplicate {name} event {action}')
                known.add(action)
        if not {'disperse','scatter','clap','lantern','chess','jam','gong','saucer','lotus','twirl','pearl','rake'} <= known:
            raise SystemExit(f'missing {name} events')
        print(name, 'distinct event paths',len(known))


def run(name, args, marker, timeout=180):
    print('> ' + name, flush=True)
    res = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding='utf-8',
                         errors='replace', timeout=timeout)
    out = res.stdout + res.stderr
    (ROOT/'build'/('check-'+name+'.log')).write_text(out, encoding='utf-8')
    if res.returncode or re.search('ERROR:|SCRIPT ERROR|WARNING:|Failed loading', out) or not re.search(marker, out):
        print(out[:4200])
        raise SystemExit(name + ' failed or stopped early')
    print(out.strip().splitlines()[-1])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--godot', default=os.environ.get('GODOT') or shutil.which('godot') or LOCAL)
    parser.add_argument('--render', action='store_true', help='also open the actual OpenGL renderer')
    parser.add_argument('--engine-only', action='store_true', help='skip the Python art and sound generators')
    opts = parser.parse_args()
    check_release_inputs()
    (ROOT/'build').mkdir(exist_ok=True)
    check_event_paths()
    run('pack',[opts.godot,'--headless','--path','.','--script','tools/pack.gd','--','--check'],'Packed cells=5608')
    for name in ('units','landscape','coasts','railway','express','court','skyline','airmap','borders','afterglow','keeps','fragments','chart','auxiliaries','tide','amber','grove','steam','sky','revel','guardians','high_magic','title','insignia','overture','heraldry','ordnance','bookmarks','band','score','rail_score','wind_score','soundscape'):
        if opts.engine_only: break
        run('art-'+name,[sys.executable,'-B','tools/'+name+'.py','--check'],'.+')
    for name,(path,marker) in SUITE.items():
        gpu = name in ('plumes','frames','input','plates','intro','skyline') or (name in ('company','parade','training','scouts','band','siege','motion','squad','tide','amber','grove','guardians','stars','skyguards','steam','court','revel','clouds','rail','voyage') and opts.render)
        if gpu and not opts.render: continue
        sizes = ['960x540','1366x768','1440x810'] if name=='input' else ['960x540']
        for size in sizes:
            flags = ['--audio-driver','Dummy','--resolution',size] if gpu else ['--headless']
            run(name+('-'+size if name=='input' else ''),
                [opts.godot,'--path','.',*flags,'--max-fps','0','--script',path], marker)
