"""Generate sequential hourly jobs so every completed hour is retained."""
from pathlib import Path

header='''name: Amelia 0.4 elapsed silent-day observation
on:
  push:
    branches: [research/amelia04-active-ingression-20261129]
    paths: [experiments/amelia04_active_20261129/silent-day.trigger]
permissions: {contents: read, actions: read}
jobs:
'''
common='''      - uses: actions/checkout@v4
        with: {persist-credentials: false}
      - uses: actions/setup-python@v5
        with: {python-version: '3.11'}
      - run: python -m pip install -q 'numpy==1.26.4' 'scipy==1.14.1'
      - uses: actions/download-artifact@v4
        with:
          name: amelia04-structured-audio
          run-id: 46326070786
          github-token: ${{ github.token }}
          path: source_input
'''

def job(n):
    previous=f'h{n-1:02}'
    name=f'h{n:02}'
    out=f'  {name}:\n'
    if n:out+=f'    needs: {previous}\n'
    out+='    runs-on: ubuntu-22.04\n    timeout-minutes: 70\n'
    out+="    env: {OMP_NUM_THREADS: '1', OPENBLAS_NUM_THREADS: '1'}\n    steps:\n"
    out+=common
    if n:
        out+=f'''      - uses: actions/download-artifact@v4
        with:
          name: amelia04-silentday-{previous}
          run-id: ${{{{ github.run_id }}}}
          github-token: ${{{{ github.token }}}}
          path: previous
'''
    extra=' --previous previous/CHECKPOINT.json --minutes 60' if n else ''
    out+=f'''      - name: Replay and observe silent process
        run: python -u experiments/amelia04_active_20261129/silent_day.py --source source_input/output/archive --out checkpoint{extra}
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: amelia04-silentday-{name}
          path: checkpoint/
          if-no-files-found: warn
          retention-days: 90
'''
    return out

output=Path(__file__).resolve().parents[2]/'.github/workflows/amelia04-silent-day-20261130.yml'
output.write_text(header+''.join(job(n) for n in range(25)))
print(output)
