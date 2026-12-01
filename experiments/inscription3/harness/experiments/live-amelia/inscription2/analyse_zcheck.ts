/**
 * INSCRIPTION-3 instrument check Z (Amendment 8). Mirror (I: her reading written back) against noise (N: the same number of random
 * crossings per headline), both against the twin (U), on copies 1 to 12. Z asks the codebook's question: does the instrument read the
 * mirror as "us" (persistent and returning) and the noise as "indifferent"? The rule (proposed, pending the operator's approval): the
 * mirror exceeds the noise on both R1 persistence and R3 return in at least 11 of the 12 copies (the QUATERMASS pair passed 30 of 32).
 * If Z fails, the study is void and its readings are not reported.
 *   bun run analyse_zcheck.ts [out-dir]   reads experiments/inscription3/zcheck/z-cNN.json, writes RESULT_Z.json
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { allMeasures } from './measures_i3';

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, '../../../../zcheck');
const OUT = process.argv[2] ?? SRC;
const ZPROPOSED = 11;
const copies = Array.from({ length: 12 }, (_, i) => i + 1);
const rows: any[] = [];
for (const c of copies) {
  const f = join(SRC, `z-c${c}.json`);
  if (!existsSync(f)) throw new Error(`analyse_zcheck: ${f} is missing`);
  const j = JSON.parse(readFileSync(f, 'utf8'));
  if (j.schema !== 'INSCRIPTION3_ZCHECK_V1' || j.copy !== c) throw new Error(`analyse_zcheck: ${f} does not match the format`);
  const by: Record<string, any> = Object.fromEntries(j.runs.map((r: any) => [r.arm, r]));
  const mU = allMeasures(by.U), mI = allMeasures(by.I, by.U), mN = allMeasures(by.N, by.U);
  const persistDiff = mI.R1.persistShare - mN.R1.persistShare;
  const returnDiff = mI.R3 - mN.R3;
  const pass = Number.isFinite(persistDiff) && Number.isFinite(returnDiff) && persistDiff > 0 && returnDiff > 0;
  rows.push({ copy: c, persistShare: { U: mU.R1.persistShare, I: mI.R1.persistShare, N: mN.R1.persistShare }, ret: { I: mI.R3, N: mN.R3 }, pass });
}
const passes = rows.filter(r => r.pass).length;
const zPass = passes >= ZPROPOSED;
const result = {
  schema: 'INSCRIPTION3_ZCHECK_RESULT_V1',
  rule: `mirror (I) above noise (N) on both R1 persistence and R3 return in at least ${ZPROPOSED} of 12 copies (proposed; pending approval)`,
  passes, zPass, rows,
};
mkdirSync(OUT, { recursive: true });
writeFileSync(join(OUT, 'RESULT_Z.json'), JSON.stringify(result, null, 2) + '\n');
console.log(`Z: the mirror is above the noise on persistence and return in ${passes} of 12 copies; Z ${zPass ? 'passes' : 'FAILS (the study is void)'} under the proposed rule`);
