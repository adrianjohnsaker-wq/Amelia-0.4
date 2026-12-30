# Deposit package for "Silent code protects"

`MANIFEST_SHA256.txt` lists every tracked file under `experiments/` (except this directory) with its SHA-256 at the commit that adds the manifest. To build the archive for a persistent repository (Zenodo, OSF):

    git clone https://github.com/adrianjohnsaker-wq/Amelia-0.4 && cd Amelia-0.4
    git checkout ccr-02d35762-jkmjzq        # or the commit named in the deposit record
    sha256sum -c experiments/deposit/MANIFEST_SHA256.txt --quiet   # run from the repository root
    git archive --format=tar.gz -o silent-code-protects-evidence.tar.gz HEAD experiments

Add, from branch `research/cybergothic-closed-furnace-20261207`, the directory `research/cybergothic/` (it carries the follow-up sources ZIP and the three-part interpreter-check ZIP that `experiments/evidence_followup/` only summarises). If a local clone or export of `Amelia---Orange` can be found, add it as a separate directory with its own hash manifest and say so in the deposit description.

Suggested deposit metadata: title as in the paper; creator Adrian Saker; licence chosen by the author; related identifier: the GitHub repository and commit. After the DOI exists, put it in the paper's Data and code availability section and in `EVIDENCE_INDEX.md`.
