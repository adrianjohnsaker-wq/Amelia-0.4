# Amendment 5 — Branch 2 archive access and edition metadata

**Date:** 2026-12-06 UTC  
**Applies to:** Branch 2 only.  
**Status:** issued before any successful corpus acquisition or outcome calculation.

## Trigger for amendment

The first Branch 2 GitHub Actions attempt (run 47716470468, commit 62dce31afd9372ff4b8f7690d4e438457088729d) failed when the registered legacy host returned HTTP 403 for the first index, `original.sacred-texts.com/jud/tku/index.htm`. The failed run artifact and logs are retained. The script stopped at that first index request, before it acquired a chapter, tokenized a corpus, sampled Wikipedia, or calculated any registered statistic. This is an acquisition failure, not a result.

## Frozen correction

The Internet Sacred Text Archive’s current site links its original-site archive at `archive.sacred-texts.com`. Before the rerun, all five fixed index paths were verified to return HTTP 200 on that archive host:

- `https://archive.sacred-texts.com/jud/tku/index.htm`
- `https://archive.sacred-texts.com/jud/sy/index.htm`
- `https://archive.sacred-texts.com/gno/th1/index.htm`
- `https://archive.sacred-texts.com/gno/th2/index.htm`
- `https://archive.sacred-texts.com/gno/th3/index.htm`

Only the host changes; the five book identifiers, directory paths, chapter enumeration rules, source titles, tokenization, corpus thresholds, analysis, and stopping rules remain as registered. The retrieval host is now explicitly allowlisted. The failed attempt is excluded from analysis and no source text or outcome from it is carried forward.

The v1.4 Mathers metadata called 1887 the edition year. The archive title page identifies its scanned edition as [1912]; 1887 is the work’s first-publication year. The acquisition manifest will record both fields. This corrects edition provenance and does not alter the selected text or its analysis.

## Version and run disposition

The Branch 2 successful confirmatory corpus acquisition and analysis will run from protocol v1.5, with the updated registration checksum and a new GitHub Actions run. Branches 1 and 3 were already dispatched against the checksum-verified v1.4 commit. Amendment 5 does not change their scripts or operationalizations; their results remain classified under v1.4. No Branch 2 inferential output exists from the failed run.
