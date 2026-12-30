"""Generic audit of every sealed study in experiments/: (1) seal-file hashes against the files at the seal commit; (2) registration text unchanged since the seal;
(3) result files against SHA-256 values logged in results_run.log when one exists; (4) re-run of the standard analysis line from run_cohort.sh on the stored results and comparison with the committed analysis JSON.
Run from experiments/ (reads the git history).  Writes audit_all_output.json."""
import subprocess, hashlib, os, re, json, glob, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def git(*a): return subprocess.run(['git', '-C', R] + list(a), capture_output=True).stdout
out = {}
for sealf in sorted(glob.glob('cybergothic_*/SEALED_REGISTRATION_SHA.txt')):
    d = 'experiments/' + os.path.dirname(sealf); rec = {}
    seal = git('log', '--diff-filter=A', '--format=%H', '-1', '--', f'{d}/SEALED_REGISTRATION_SHA.txt').decode().strip(); rec['seal_commit'] = seal
    lines = [l for l in git('show', f'{seal}:{d}/SEALED_REGISTRATION_SHA.txt').decode().splitlines() if l and not l.startswith('#')]
    bad = []
    for l in lines:
        h, f = l.split(None, 1); blob = git('show', f'{seal}:{os.path.normpath(os.path.join(d, f.strip()))}') or git('show', f'{seal}:experiments/{f.strip()}')
        if hashlib.sha256(blob).hexdigest() != h: bad.append(f.strip())
    rec['seal_files'] = len(lines); rec['seal_mismatch'] = bad
    rec['registration_unchanged'] = git('show', f'{seal}:{d}/REGISTRATION.md') == open(f'{R}/{d}/REGISTRATION.md', 'rb').read()
    res = git('log', '-1', '--format=%H', '--', f'{d}/results').decode().strip(); rec['last_results_commit'] = res
    log = f'{R}/{d}/results_run.log'; files = sorted(glob.glob(f'{R}/{d}/results/*.json.xz') + glob.glob(f'{R}/{d}/results/*.json.gz'))
    shas = re.findall(r'sha256 ([0-9a-f]{64})', open(log).read()) if os.path.exists(log) else []
    rec['raw_files'] = len(files); rec['raw_sha256'] = {os.path.basename(f): hashlib.sha256(open(f, 'rb').read()).hexdigest() for f in files}; rec['raw_bytes'] = sum(os.path.getsize(f) for f in files)
    rec['raw_sha_logged_and_matching'] = sum(hashlib.sha256(open(f, 'rb').read()).hexdigest() in shas for f in files) if shas else None
    rec['replay_lines'] = re.findall(r'replayed \d+ seeds, \d+ mismatches', open(log).read()) if os.path.exists(log) else []
    sh = f'{R}/{d}/run_cohort.sh'; rr = []
    if os.path.exists(sh):
        for l in open(sh):
            m = re.search(r'python3 (analyse\w*\.py) (\S+) --label (\S+) --out (\S+)', l)
            if m: rr.append(m.groups())
    rec['analysis_rerun'] = []
    for scr, inp, lab, outp in rr:
        for t in ('hybrid', 'canonical'):
            i = inp.replace('$t', t); o = outp.replace('${t}', t).replace('$t', t); l = lab.replace('$t', t)
            if not os.path.exists(f'{R}/{d}/{i}') or not os.path.exists(f'{R}/{d}/{o}'): continue
            tmp = f'/tmp/audit_{os.path.basename(d)}_{t}.json'
            subprocess.run(['python3', '-I', f'{R}/{d}/{scr}', f'{R}/{d}/{i}', '--label', l, '--out', tmp], capture_output=True, cwd=f'{R}/{d}')
            try: rec['analysis_rerun'].append((os.path.basename(o), json.load(open(tmp)) == json.load(open(f'{R}/{d}/{o}'))))
            except Exception as e: rec['analysis_rerun'].append((os.path.basename(o), 'error'))
    out[d] = rec; print(d, rec['seal_files'], rec['seal_mismatch'], rec['registration_unchanged'], rec['raw_files'], rec['raw_sha_logged_and_matching'], rec['analysis_rerun'], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audit_all_output.json'), 'w'), indent=1)
