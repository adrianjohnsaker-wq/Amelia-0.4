# Amendment 6 — Branch 2 gzip source payload handling

**Date:** 2026-12-06 UTC  
**Applies to:** Branch 2 only.  
**Status:** issued before complete corpus acquisition, AQ calculation, or outcome inspection.

## Trigger and preserved failure

Branch 2 v1.5 run `47717670793` (commit `54894e42e96b2963ec085209b3c9572c609af57b`; registered input digest `cf13031e632adcc1ceff3e6bd5b2b5344a3604bf942c18eec7ffd77cb0289aaf`) stopped at the first Mead volume. The index link is labelled `Text [Zipped]`, but points to `https://archive.sacred-texts.com/gno/th1/th1.txt.gz`. The response was a valid gzip stream rather than a ZIP archive. The acquired compressed bytes are preserved in run artifact `16015938874`; the artifact SHA-256 is `56e18843f9256c092e0df23fa1534d698070603667d20c2e47782e317999147e`. The compressed source payload was 328,749 bytes with SHA-256 `0b5bd4658c96a9da5fdec7d9a8d442c3fcaa0cb16de74a3bc4313b6028e11025`; its gzip-decompressed text is 871,805 bytes.

The artifact also confirms that the preceding Mathers and Kalisch HTML pages and the Mead volume I index were fetched and preserved. The failed code path did not decompress or tokenize the gzip payload, finish Mead volumes II–III, acquire Wikipedia or generate the random-string corpus, or compute AQ frequencies, KL divergence, permutations, or PN outcomes. The run is an acquisition/decoder failure, not a partial result; its downloaded bytes are not reused in the confirmatory run.

## Frozen correction

The script now distinguishes ZIP archives by ZIP file signature and gzip streams by gzip signature. ZIP members continue through the registered HTML/text extraction path. A gzip-compressed `.txt` source is decompressed into one document for that fixed volume; the original compressed bytes are retained and hashed in the source manifest. Decompressed output retains the existing 50 MB source guard. Any other payload fails explicitly with its SHA-256 rather than being treated as a ZIP.

This corrects the file-container decoder only. The five source indices and paths, all chapter/page links, complete-volume inclusion, selected source editions, corpus floor, tokenizer, AQ valuation, random control, permutation/bootstrap procedures, seeds, stopping rules, and interpretive limits are unchanged. No acquired page or statistic from run `47717670793` is carried into the new run. Branch 2 is frozen as v1.6 before the next acquisition attempt; Branches 1 and 3 remain classified under v1.4.
