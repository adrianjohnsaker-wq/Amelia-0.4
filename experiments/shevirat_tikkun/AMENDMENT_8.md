# Amendment 8 — Full Wikipedia article revisions

**Date:** 2026-12-07 UTC  
**Applies to:** Branch 2 only.  
**Status:** issued before complete corpus acquisition, AQ calculation, or outcome inspection.

## Trigger and forensic diagnosis

Branch 2 v1.7 run `47718771870` (commit `907b972126a1ee89166fca9bc32bc88ee70ed8bb`; preregistration digest `96796826f223562f28c9f070930db4e69574ae9b7ec1b089068410e6676be0fe`) completed 400 API batches but acquired only 56,042 eligible alphabetic tokens, below the frozen 120,000-token floor. The run artifact is `16016941093`, uploaded ZIP SHA-256 `dfc45d5826aa96f8c347b9f76cd96fd4a817b5cf6c580fad660305374ec8e30c`.

Inspection of all 400 saved responses found 10 page IDs per batch but only one `extract` field per batch. Each response warned that `exchars=6000` exceeded the API's 1,200-character maximum and that `exlimit` had been reduced to 1. The code had treated this response as a 10-page corpus batch and silently counted the single available extract. No complete 120,000-token Wikipedia sample was frozen and no AQ, KL, permutation, bootstrap, or PN outcome was computed. No pages from this partial acquisition are carried into the next run.

The original study calls for a large sample of general Wikipedia prose. An extract-only API response would have tested a different corpus. The correction below retrieves each selected page's full, revision-identified content and restores the intended article-level corpus.

## Frozen correction

The Wikipedia random-page generator now requests `prop=revisions` with `rvprop=ids|content`, `rvslots=main`, and one revision per selected page. MediaWiki documents revisions as usable with a generator, while its TextExtracts module is limited to 1,200 characters and is not suitable for this multi-page generator design. API errors or warnings now stop acquisition explicitly rather than being interpreted as empty article text.

The raw Wikitext and revision IDs are retained in the raw API snapshots. Text is rendered deterministically with pinned `mwparserfromhell==0.7.1`, using `strip_code(normalize=True, collapse=True)`: wiki markup, tags, and templates are stripped; link display text remains. The mainspace random generator, redirect exclusion, title exclusions, 120,000-token floor, retrieval pacing, tokenizer, corpus balance, random-letter control, statistical tests, seeds, and stopping rules remain unchanged. This is a correction to the failing API extraction implementation, not a data-selected change. Branch 2 is frozen as v1.8; Branches 1 and 3 remain classified under v1.4.

## References

- MediaWiki, “API:Revisions,” accessed 2026-12-07: <https://www.mediawiki.org/wiki/API:Revisions>.
- MediaWiki, “Extension:TextExtracts,” accessed 2026-12-07: <https://www.mediawiki.org/wiki/Extension:TextExtracts>.
- mwparserfromhell, “Package API,” version 0.7.1, accessed 2026-12-07: <https://mwparserfromhell.readthedocs.io/en/v0.7.1/api/mwparserfromhell.html>.
