"""Compare central values quoted in the condensed paper with numbers stored in each study's committed analysis files (value found anywhere in the study's results/*.json, rounded to the quoted precision)."""
import json, glob, sys, os
def nums(o, acc):
    if isinstance(o, dict):
        for v in o.values(): nums(v, acc)
    elif isinstance(o, list):
        for v in o: nums(v, acc)
    elif isinstance(o, (int, float)) and not isinstance(o, bool): acc.append(float(o))
    return acc
def has(acc, v, dec, pct=False):
    return any(abs(round(x * k, dec) - v) < 10 ** -dec * 0.51 for x in acc for k in ((1, 100) if pct else (1,)))
# study dir -> list of (label, value, decimals, percent_scale)
C = {
'cybergothic_introresid6': [('RESID-6 diff', 13.83, 2, True), ('RESID-6 lo', 12.14, 2, True), ('RESID-6 hi', 15.52, 2, True), ('eligible', 2603, 0, False), ('intact survivors', 2371, 0, False), ('ruptured survivors', 2011, 0, False)],
'cybergothic_introresid5': [('RESID-5 chrono only', 3.26, 2, True), ('lo', 2.37, 2, True), ('hi', 4.18, 2, True), ('nonfatal', -0.16, 2, True), ('reduction', 3.42, 2, True), ('count cap', 3.72, 2, True), ('remaining', -0.46, 2, True), ('eligible', 3040, 0, False)],
'cybergothic_intronmech': [('R4-REP slide adv suppressed', 6.0, 1, True), ('R4-REP interaction', 11.7, 1, True), ('lo', 6.3, 1, True), ('hi', 17.0, 1, True)],
'cybergothic_intronmech_r7': [('MECH-2 hybrid inter', 6.3, 1, True), ('lo', 0.5, 1, True), ('hi', 12.0, 1, True), ('canonical inter', 7.6, 1, True), ('lo', 2.1, 1, True), ('hi', 12.8, 1, True), ('total hyb', 10.0, 1, True), ('total can', 9.5, 1, True), ('n hyb', 410, 0, False), ('n can', 423, 0, False)],
'cybergothic_intronmech4': [('MECH-4 residual', 3.24, 2, True), ('lo', 1.39, 2, True), ('hi', 5.09, 2, True), ('reduction', 3.08, 2, True), ('n', 1297, 0, False)],
'cybergothic_introclose': [('CLOSE hyb free', 11.2, 1, True), ('lo', 9.6, 1, True), ('hi', 12.8, 1, True), ('CLOSE can free', 13.0, 1, True), ('lo', 11.3, 1, True), ('hi', 14.7, 1, True), ('closed hyb', -0.1, 1, True), ('closed can', -0.2, 1, True), ('n hyb', 2521, 0, False), ('n can', 2584, 0, False)],
'cybergothic_intronsel': [('SEL-1 silent-active', 30.42, 2, False), ('lo', 27.40, 2, False), ('hi', 33.45, 2, False), ('silent-bare', 43.28, 2, False), ('silent mean', 97.6, 1, False), ('active mean', 67.2, 1, False), ('bare mean', 54.3, 1, False), ('120u', 17.76, 2, False), ('second tail', 37.18, 2, False)],
'cybergothic_intronsel2': [('SEL-2 barred', 34.07, 2, False), ('lo', 30.95, 2, False), ('hi', 37.14, 2, False), ('unbarred', 29.89, 2, False)],
'cybergothic_intronpop': [('POP all silent hyb', 30.6, 1, False), ('POP can', 27.5, 1, False), ('free-riding hyb', 0.36, 2, False), ('free-riding can', -0.49, 2, False)],
'cybergothic_intronchance': [('CHANCE observed', 807, 0, False), ('expected', 797, 0, False), ('per pop', 0.04, 2, False)],
'cybergothic_intronret': [('RET 120', 1.96, 2, True), ('RET 240', 6.52, 2, True)],
'cybergothic_wire': [('WIRE random-canon', 0.054, 3, False), ('lo', 0.034, 3, False), ('hi', 0.080, 3, False), ('retained syzygy', 0.032, 3, False), ('broken-retained', 0.012, 3, False)],
'cybergothic_solar2': [('SOLAR-2 closed-open', 0.096, 3, False), ('canon-random', -0.085, 3, False), ('S50 canon', 1.021, 3, False), ('S50 random', 1.107, 3, False), ('S50 open', 1.011, 3, False)],
'cybergothic_basemat': [('BASE-1 extinct hyb', 0.08, 3, False), ('extinct can', 0.121, 3, False), ('entropy hyb', -0.289, 3, False), ('entropy can', -0.394, 3, False)],
'cybergothic_econ': [('ECON A2 E hyb', 0.269, 3, False), ('ECON A2 E can', 0.430, 3, False), ('ECON A3 E hyb', -0.222, 3, False), ('ECON B7 E can', 0.433, 3, False)],
}
res = {}
for d, items in C.items():
    acc = []
    for f in glob.glob(f'{d}/results/*.json') + glob.glob(f'{d}/*.json'):
        try: nums(json.load(open(f)), acc)
        except Exception: pass
    res[d] = [(lab, v, has(acc, v, dec, pct)) for lab, v, dec, pct in items]
    miss = [(l, v) for l, v, ok in res[d] if not ok]
    print(f'{d}: {len(items) - len(miss)}/{len(items)} found', 'MISSING:' + str(miss) if miss else '')
json.dump(res, open('check_values_output.json', 'w'), indent=1)
