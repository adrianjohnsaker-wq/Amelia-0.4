# Provenance: the Desire line (fep-inversion) in Amelia-0.4, moved 30 November 2026

**Source.** The local clone of Amelia---Orange at `/home/user/Amelia---Orange`, commit `ded11d804c06f6bad33bb598afc6ebae7c7b26fe` (the remote-tracking branch `origin/fep-inversion-20261116`; committed 2026-11-18 22:48:37 UTC). The Orange repository is disabled on GitHub (reason given: terms of service, 26 November 2026). Nothing was fetched from GitHub: the files were read from the local object store of that clone.

**What was copied.** Paths are kept as they were in Orange, so the sealed bundles can be checked against the copies.

- 218 code and document files, 1,192,366 bytes (`MANIFEST.tsv`). Each was written from its git blob and re-hashed in this repository: 0 mismatches.
- The raw run outputs of 14 studies: 2,670 JSON files, 63,151,358 bytes, archived unchanged as `<study>/result/runs.tar.xz` (7,546,804 bytes in total; file counts, sizes and sha256 in `RUN_ARCHIVES.tsv`). The Orange commit holds the same files.
- The sealing workflow of FEP-INV-1, `.github/workflows/fep-inv1.yml` (blob `677ce40a`), unchanged. It fires only on pushes to `fep-inversion-20261116`, which does not exist in this repository, so it does nothing here.

**Not copied.** 29 `*.trigger` files (listed in `MANIFEST.tsv`). They would fire workflows that exist only in the Orange repository.

**Checks.**
- The 37 sealed sources of FEP-INV-1 (`seal/FEP_INV1_BUNDLE.json`, 16 November) hash-match in this repository: 37 of 37.
- A text scan of the copied files for API keys, tokens and passwords found nothing.
- Mirror equivalence (`eqcheck.mjs`, Node v22.23.5): `MIRROR_EQUIVALENT`.

**Seed blocks used in the Orange studies** (read from the run file names): 1001–1030, 2001–2030, 2101–2130, 4001–4030, 6001–6030, 8001–8030, 10001–10030, 11001–11030, 13001–13030, 15001–15030, 17001–17030, 19001–19030, 20001–20030, 21001–21030. The FEP-INV-1 replication uses 41001–41030 (`replication1/REGISTRATION.md`).

**Not moved.** Two scheduled tasks in the operator's account read the blocked repository and were not changed: the WORLD-2 readiness check (it reads the Orange branch `world-live`, which can no longer be updated, and WORLD-2 needs a new world-data collector here first) and the live-experiment monitor.
