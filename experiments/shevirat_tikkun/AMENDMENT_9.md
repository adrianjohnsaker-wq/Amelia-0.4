# Amendment 9 — Single-page Wikipedia sampling requests

**Date:** 2026-12-07 UTC  
**Applies to:** Branch 2 only.  
**Status:** issued before any article text was acquired by the v1.8 run and before any corpus outcome was computed.

## Trigger and preserved failure

Branch 2 v1.8 run `47720521062` (commit `fae088e28bdfe956aa77f762613b355a2c328c83`; preregistration digest `5131ca24c6c9eb96cddb63b097bdc925d7c67bdb7ae06944b526f73b59f5e72c`) stopped on its first Wikipedia request with API error `invalidparammix`: the query included `rvlimit`, which the MediaWiki revisions module permits only when querying one page directly, not when a generator supplies the pages. The run artifact is `16017670640`, uploaded ZIP SHA-256 `e765ac3a138f804013ce3ab190c0504728f99fa12d85b31d9e14800c09f31fa3`. The failure occurred before any random article text was acquired or any AQ analysis was run.

Separately, MediaWiki documents that `generator=random` returns pages in a fixed sequence after a random starting point. Returning multiple pages from one request therefore creates a batch cluster that does not match the document-level permutation and bootstrap unit frozen for the text analysis.

## Frozen correction

The query now requests `grnlimit=1`: every request supplies one random mainspace article, so each article has its own random starting point and remains the analysis/resampling unit. The invalid `rvlimit` parameter is removed. The revisions module returns the latest revision for each page by default; `rvprop=ids|content` and `rvslots=main` retain its revision ID and full text. Redirect filtering, title exclusions, full-text parsing, request pacing, 120,000-token floor, and all AQ/statistical methods remain as specified.

The next fresh corpus acquisition is frozen as Branch 2 v1.9. No text from earlier failed acquisitions is carried forward. Branches 1 and 3 remain classified under v1.4.

## References

- MediaWiki, “API:Random,” accessed 2026-12-07: <https://www.mediawiki.org/wiki/API:Random>.
- MediaWiki, “API:Revisions,” accessed 2026-12-07: <https://www.mediawiki.org/wiki/API:Revisions>.
