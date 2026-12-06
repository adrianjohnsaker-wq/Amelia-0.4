# Amendment 7 — Wikimedia request identification and throttling

**Date:** 2026-12-06 UTC  
**Applies to:** Branch 2 only.  
**Status:** issued before complete corpus acquisition, AQ calculation, or outcome inspection.

## Trigger and preserved failure

Branch 2 v1.6 run `47718333859` (commit `ea1bd64fc1fc9677becec3fcb1a8ef3460c76543`; preregistration digest `bdbeed1359c39ec09d8d82b12e61b9f2e1e3144ae0e315a3939a07ed02264046`) successfully decoded all five fixed theory-laden sources, then stopped while sampling the registered English Wikipedia comparison because the API returned HTTP 429 after the client's short retry schedule. The failed run artifact is `16015834234`, with uploaded ZIP SHA-256 `b7bb2573a4da29c43475577b8eb66b7abf1059f836569345fa2c8036eb4b275c`.

The 120,000-token Wikipedia corpus was not completed; the three corpora were not frozen as analysis inputs; and no AQ zone counts, KL divergence, permutation, bootstrap, or PN result was computed. This is an acquisition failure, not a partial result. No pages or text from this run are carried into the next acquisition attempt.

## Frozen correction

Before the new run, the official Wikimedia rate-limit guidance was checked. It recommends a meaningful User-Agent with contact information, no more than three concurrent requests, and honoring `Retry-After` on 429/503 responses. The client now identifies this public repository in the User-Agent, keeps requests sequential, spaces Wikipedia API batches by at least one second, parses `Retry-After` as either seconds or an HTTP date, and uses bounded exponential backoff when the header is absent. It retries up to eight attempts and records each delay in the workflow log.

This corrects request etiquette and transient-error handling only. The API, random-mainspace generator, title exclusions, Wikipedia token floor, source texts, tokenization, corpus construction, random-letter control, seeds, statistical tests, and interpretive limits are unchanged. The next fresh acquisition is frozen as Branch 2 protocol v1.7. Branches 1 and 3 remain classified under v1.4.

## Reference

Wikimedia Foundation, “Wikimedia APIs/Rate limits,” accessed 2026-12-06: <https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits>.
