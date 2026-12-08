# Separate genotype-interpreter implementations

This is an independently written JavaScript implementation of two components of the archived Python ecology, developed by the same analyst with access to the archived code and specification. It imports none of the original simulation code. It is a software cross-check, not a blind independent-laboratory study and not a complete second ecological simulator.

- R6 self-parsing genome: parse 80 <zone> … 09 genes and 60 … 09 introns and implement the four original reading modes. The comparison covers 252,440 position/mode decisions on 1,381 genomes: four intervention forms for each of the 262 qualifying birth-study encounters, 300 seeded generated genomes and eleven hand-specified edge genomes at three zones each. Original-engine decisions and separate JavaScript decisions agree in all cases.
- R4 promoter interpreter: implement slide and jump behavior, zone matching, regulatory headers, interrupted ancestry-tagged cassettes, and quiescence. The comparison covers 21,197 decision cases (eleven mode/policy combinations for each of 927 observed action-boundary states from 32 cohort seeds and 1,000 seeded generated states). Original-engine decisions and separate JavaScript decisions agree in all cases.

Reproduction within the full evidence directory: `PYTHONHASHSEED=0 python cybergothic_independent_core/interpreters/generate_self_fixtures.py /tmp/self.jsonl`, then `node cybergothic_independent_core/interpreters/independent_interpreters.mjs /tmp/self.jsonl`; similarly use `generate_promoter_fixtures.py` and a separate file. Fixture generation requires the original source and complete saved birth cohort. The bundled JSONL fixtures preserve every input and expected original-engine output, so the JavaScript comparisons can also be rerun without the Python source: unzip and call the Node comparator on each fixture file.

These checks cover genotype selection at the given states. They do not independently implement environmental dynamics, resource flow, mutation, transfer, reproduction, random streams, population development, R4 survival outcomes or LIFETIME diversity. The user's request for a complete independent ecology and prospective replication therefore remains unfinished.


Public archive: concatenate INTERPRETER_CHECK.zip.b64.part01, part02 and part03, in that order, and base64-decode them. The resulting ZIP SHA-256 is bf4d3e59f9a53bee01702bc43353ef220d06465cf09c09dac3fd2648da931801. The ZIP contains the comparator, all original-engine expectation fixtures, verification summaries and source hashes.
