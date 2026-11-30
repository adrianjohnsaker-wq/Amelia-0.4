"""Generate a 24-hour study with a durable artifact every ten minutes."""
from pathlib import Path

header='''name: Amelia 0.4 durable-memory silent day
on:
  push:
    branches: [research/amelia04-active-ingression-20261129]
    paths: [experiments/amelia04_active_20261129/durable-silent.trigger]
permissions: {contents: read, actions: read}
jobs:
'''
setup='''    runs-on: ubuntu-22.04
    timeout-minutes: 75
    env: {OMP_NUM_THREADS: '1', OPENBLAS_NUM_THREADS: '1'}
    steps:
      - uses: actions/checkout@v4
        with: {persist-credentials: false}
      - uses: actions/setup-python@v5
        with: {python-version: '3.11'}
      - run: python -m pip install -q 'numpy==1.26.4' 'scipy==1.14.1'
'''
bootstrap='''  h00:
'''+setup+'''      - uses: actions/download-artifact@v4
        with:
          name: amelia04-structured-audio
          run-id: 46326070786
          github-token: ${{ github.token }}
          path: source_input
      - uses: actions/download-artifact@v4
        with:
          name: amelia04-active-acoustic-loop
          run-id: 46325743791
          github-token: ${{ github.token }}
          path: active_input
      - name: Verify fresh-process restore and memory controls
        env: {AMELIA_ARCHIVE_DIR: source_input/output/archive, AMELIA_ACTIVE_DIR: active_input/active}
        run: python -u experiments/amelia04_active_20261129/test_durable_memory.py -v
      - name: Prepare full checkpoints from the recorded source histories
        run: python -u experiments/amelia04_active_20261129/durable_silent_day.py bootstrap --archive source_input/output/archive --active active_input/active --out initial
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: amelia04-durable-h00
          path: initial/
          if-no-files-found: warn
          retention-days: 90
'''

def job(n):
    name=f'h{n:02}';prior=f'h{n-1:02}'
    artifact='amelia04-durable-h00' if n==1 else f'amelia04-durable-{prior}-c06'
    out=f'  {name}:\n    needs: {prior}\n'+setup
    out+=f'''      - uses: actions/download-artifact@v4
        with:
          name: {artifact}
          run-id: ${{{{ github.run_id }}}}
          github-token: ${{{{ github.token }}}}
          path: previous
'''
    for k in range(1,7):
        prev='previous' if k==1 else f'chunk{k-1:02}'
        current=f'chunk{k:02}'
        out+=f'''      - name: Restore and run ten source-free minutes ({k}/6)
        run: python -u experiments/amelia04_active_20261129/durable_silent_day.py resume --previous {prev}/CHECKPOINT.json --out {current} --ticks 10
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: amelia04-durable-{name}-c{k:02}
          path: {current}/
          if-no-files-found: warn
          retention-days: 90
'''
    return out

dest=Path(__file__).resolve().parents[2]/'.github/workflows/amelia04-durable-silent-20261130.yml'
dest.write_text(header+bootstrap+''.join(job(n) for n in range(1,25)))
print(dest)
