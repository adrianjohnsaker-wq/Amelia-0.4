import subprocess, hashlib, os, sys, re, json
R='/home/user/Amelia-0.4'
S={'BASE-1':('experiments/cybergothic_basemat','f7db6d28f9fda2860c492fff14c137a40bc43c78','8335bed074ab0a294d1e035d49e27d5bfde396bb','base1','base-1-v1','analyse_bm.py'),
 'BASE-2':('experiments/cybergothic_cycle','9a02b87132dea722588d4eb6edc91a469a0b17f7','13133c0ec24283f1f20931f9711425f13f8f8f02','base2','base-2-v1','analyse_cy.py'),
 'BASE-3':('experiments/cybergothic_dose','b6f0290b5cf422d1270e15a79536ccb1332ba045','df1b4d4e3d697be2f308d606683773781ab3565a','base3','base-3-v1','analyse_ds.py'),
 'BASE-4':('experiments/cybergothic_lumpy','86097b83b4d24b7db736a0d7f2f5f05e52369302','44bf50caa1a3f49953872ee3d2ccef80337855cc','base4','base-4-v1','analyse_lm.py'),
 'ECON-RET':('experiments/cybergothic_econ','5899244b99a4c9bc5127a7616f95abcc874724f0','50b87955fa5c07808432341925f9894c790166d3','econ','econ-ret-v1','analyse_ec.py')}
def git(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True).stdout
sel=sys.argv[1:] or list(S)
for name in sel:
    d,seal,res,stem,label,an=S[name]; print('==',name)
    lines=[l for l in git('show',f'{seal}:{d}/SEALED_REGISTRATION_SHA.txt').decode().splitlines() if not l.startswith('#')]
    bad=[]
    for l in lines:
        h,f=l.split(None,1); blob=git('show',f'{seal}:{os.path.normpath(os.path.join(d,f))}')
        if hashlib.sha256(blob).hexdigest()!=h: bad.append(f)
    print(' seal file hashes checked:',len(lines),'mismatch:',bad)
    # registration unchanged between seal and now?
    reg_now=open(f'{R}/{d}/REGISTRATION.md','rb').read(); reg_seal=git('show',f'{seal}:{d}/REGISTRATION.md')
    print(' registration identical to sealed text:',reg_now==reg_seal)
    # results at results commit
    log=git('show',f'{res}:{d}/results_run.log').decode()
    shas=re.findall(r'sha256 ([0-9a-f]{64})',log)
    files=sorted(f for f in git('ls-tree','--name-only',res,f'{d}/results/').decode().split() if f.endswith('.json.xz'))
    for f,s in zip(files,shas):
        blob=git('show',f'{res}:{f}'); print(' ',os.path.basename(f),'matches logged sha256:',hashlib.sha256(blob).hexdigest()==s, '| gates passed:',log.count('GATE PASS'),'replay:',re.findall(r'replayed \d+ seeds, \d+ mismatches',log))
    print(' results commit later than seal:',int(git('log','-1','--format=%ct',res))>int(git('log','-1','--format=%ct',seal)))
    for t in ('hybrid','canonical'):
        f=f'{d}/results/{stem}_{t}.json.xz'
        out=f'/tmp/claude-0/-home-user-Amelia-0-4/b683e329-0763-5d04-96fc-d5e170da894e/scratchpad/audit/{stem}_{t}_re.json'
        subprocess.run(['python3','-I',f'{R}/{d}/{an}',f'{R}/{f}','--label',f'{label}-{t}' if label!='base-4-v1' else f'{label}-{t}','--out',out],capture_output=True)
        try:
            a=json.load(open(out)); b=json.load(open(f'{R}/{d}/results/{stem}_{t}_analysis.json')); print(' ',t,'re-analysis equals committed analysis:',a==b)
        except Exception as e: print(' ',t,'re-analysis failed',e)
