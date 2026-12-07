#!/usr/bin/env python3
"""Branch 2: acquire frozen public-domain texts/Wikipedia extracts and test AQ."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import html
import itertools
import json
import math
import platform
import random
import re
import time
import unicodedata
import zipfile
import io
from email.utils import parsedate_to_datetime
import mwparserfromhell
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urljoin, urlparse
from urllib.request import Request, urlopen

import numpy as np
import scipy


SOURCES = [
    {"key": "mathers_kabbalah_unveiled", "url": "https://archive.sacred-texts.com/jud/tku/index.htm", "prefix": "/jud/tku/"},
    {"key": "kalisch_sepher_yezirah", "url": "https://archive.sacred-texts.com/jud/sy/index.htm", "prefix": "/jud/sy/"},
    {"key": "mead_thrice_greatest_hermes_v1", "url": "https://archive.sacred-texts.com/gno/th1/index.htm", "prefix": "/gno/th1/"},
    {"key": "mead_thrice_greatest_hermes_v2", "url": "https://archive.sacred-texts.com/gno/th2/index.htm", "prefix": "/gno/th2/"},
    {"key": "mead_thrice_greatest_hermes_v3", "url": "https://archive.sacred-texts.com/gno/th3/index.htm", "prefix": "/gno/th3/"},
]
SOURCE_METADATA = [
    {"key": "mathers_kabbalah_unveiled", "author": "S. L. MacGregor Mathers", "title": "The Kabbalah Unveiled", "publication_year": 1912, "first_publication_year": 1887,
     "archive_url": "https://archive.sacred-texts.com/jud/tku/index.htm"},
    {"key": "kalisch_sepher_yezirah", "author": "Isidor Kalisch", "title": "Sepher Yezirah", "publication_year": 1877,
     "archive_url": "https://archive.sacred-texts.com/jud/sy/index.htm"},
    {"key": "mead_thrice_greatest_hermes_v1", "author": "G. R. S. Mead", "title": "Thrice-Greatest Hermes, Volume I", "publication_year": 1906,
     "archive_url": "https://archive.sacred-texts.com/gno/th1/index.htm"},
    {"key": "mead_thrice_greatest_hermes_v2", "author": "G. R. S. Mead", "title": "Thrice-Greatest Hermes, Volume II", "publication_year": 1906,
     "archive_url": "https://archive.sacred-texts.com/gno/th2/index.htm"},
    {"key": "mead_thrice_greatest_hermes_v3", "author": "G. R. S. Mead", "title": "Thrice-Greatest Hermes, Volume III", "publication_year": 1906,
     "archive_url": "https://archive.sacred-texts.com/gno/th3/index.htm"},
]
ALLOWED_HOSTS = {"archive.sacred-texts.com", "sacred-texts.com", "www.sacred-texts.com", "en.wikipedia.org"}
TITLE_EXCLUSIONS = ("kabbalah", "qabalah", "cabala", "numogram", "occult", "hermetic", "esoteric", "numerolog")
TARGET_WIKI_TOKENS = 120_000
MIN_KH_TOKENS = 100_000
RANDOM_SEED = 0xA9030401
TOKEN_RE = re.compile(r"[A-Za-z]+")
CHAR_VALUES = {str(i): i for i in range(10)} | {chr(ord("A") + i): 10 + i for i in range(26)}
RETRIEVED = datetime.now(timezone.utc).isoformat()
WIKIPEDIA_MIN_INTERVAL_SECONDS = 1.0


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def retry_after_seconds(value: str | None) -> float | None:
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except (TypeError, ValueError, OverflowError):
        try:
            retry_at = parsedate_to_datetime(value)
            if retry_at.tzinfo is None:
                retry_at = retry_at.replace(tzinfo=timezone.utc)
            return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return None


def url_fetch(url: str, timeout: int = 45, retries: int = 8) -> bytes:
    host = urlparse(url).hostname
    if host not in ALLOWED_HOSTS:
        raise ValueError(f"source host not on preregistered allowlist: {host}")
    req = Request(url, headers={"User-Agent": "Amelia-0.4 research/1.0 (+https://github.com/adrianjohnsaker-wq/Amelia-0.4)"})
    for attempt in range(retries):
        try:
            with urlopen(req, timeout=timeout) as response:
                data = response.read()
                if len(data) > 50_000_000:
                    raise ValueError("source payload exceeds 50 MB guard")
                return data
        except HTTPError as exc:
            if attempt + 1 == retries:
                raise RuntimeError(f"fetch failed after {retries} attempts: {url}: {exc}") from exc
            if exc.code in {429, 503}:
                delay = retry_after_seconds(exc.headers.get("Retry-After"))
                if delay is None:
                    delay = min(2 ** attempt, 300)
            else:
                delay = min(0.75 * (attempt + 1), 10)
            print(f"HTTP {exc.code} from {host}; retry {attempt + 2}/{retries} after {delay:.1f} s")
            time.sleep(delay)
        except (URLError, TimeoutError) as exc:
            if attempt + 1 == retries:
                raise RuntimeError(f"fetch failed after {retries} attempts: {url}: {exc}") from exc
            delay = min(2 ** attempt, 60)
            print(f"Network fetch error from {host}; retry {attempt + 2}/{retries} after {delay:.1f} s")
            time.sleep(delay)
    raise AssertionError("unreachable")


class AnchorParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []
        self._href: str | None = None
        self._parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            self._href = dict(attrs).get("href")
            self._parts = []

    def handle_data(self, data):
        if self._href is not None:
            self._parts.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "a" and self._href is not None:
            self.links.append((self._href, " ".join(self._parts).strip()))
            self._href = None; self._parts = []


class BodyTextParser(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "nav", "header", "footer"}
    BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "hr", "section"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0
        self.in_body = False

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag == "body": self.in_body = True
        if tag in self.SKIP: self.skip += 1
        if self.in_body and self.skip == 0 and tag in self.BLOCK: self.parts.append(" ")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in self.SKIP and self.skip: self.skip -= 1
        if tag.lower() == "body": self.in_body = False
        if self.in_body and self.skip == 0 and tag in self.BLOCK: self.parts.append(" ")

    def handle_data(self, data):
        if self.in_body and self.skip == 0: self.parts.append(data)


def html_to_text(data: bytes) -> str:
    text = data.decode("utf-8", errors="replace")
    parser = BodyTextParser(); parser.feed(text)
    value = html.unescape(" ".join(parser.parts))
    return re.sub(r"\s+", " ", value).strip()


def corpus_tokens(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFKD", text).encode("ascii", errors="ignore").decode("ascii").upper()
    return TOKEN_RE.findall(normalized)


def wikipedia_wikitext_to_text(wikitext: str) -> str:
    """Convert a revision's full Wikitext to visible text using the pinned parser."""
    return str(mwparserfromhell.parse(wikitext).strip_code(normalize=True, collapse=True))


def aq_value(token: str) -> int:
    return sum(CHAR_VALUES[ch] for ch in token if ch in CHAR_VALUES)


def digital_root(n: int) -> int:
    return 0 if n == 0 else 1 + ((n - 1) % 9)


def aq_zone(token: str) -> int:
    return digital_root(aq_value(token))


def safe_basename(url: str) -> str:
    name = Path(urlparse(url).path).name or "index.html"
    return re.sub(r"[^A-Za-z0-9._-]", "_", name)


def extract_source(source: dict, raw_root: Path) -> tuple[list[dict], list[dict]]:
    index_url = source["url"]
    index_bytes = url_fetch(index_url)
    index_path = raw_root / source["key"] / "index.html"
    index_path.parent.mkdir(parents=True, exist_ok=True); index_path.write_bytes(index_bytes)
    anchors = AnchorParser(); anchors.feed(index_bytes.decode("utf-8", errors="replace"))
    zip_links = []
    page_links = set()
    for href, label in anchors.links:
        absolute = urljoin(index_url, href)
        parsed = urlparse(absolute)
        if parsed.hostname not in ALLOWED_HOSTS or source["prefix"] not in parsed.path:
            continue
        if parsed.path.lower().endswith(".zip") or "zipped" in label.lower():
            zip_links.append(absolute)
        elif parsed.path.lower().endswith((".htm", ".html")) and parsed.path.rstrip("/").split("/")[-1].lower() not in {"index.htm", "index.html", "pageidx.htm", "pageidx.html"}:
            page_links.add(absolute)

    docs: list[dict] = []
    raw_manifest: list[dict] = [{"source": source["key"], "url": index_url, "path": str(index_path.relative_to(raw_root)), "sha256": sha256_bytes(index_bytes), "bytes": len(index_bytes), "kind": "index"}]
    if zip_links:
        zip_url = sorted(set(zip_links))[0]
        payload = url_fetch(zip_url)
        zpath = raw_root / source["key"] / safe_basename(zip_url)
        zpath.write_bytes(payload)
        raw_manifest.append({"source": source["key"], "url": zip_url, "path": str(zpath.relative_to(raw_root)), "sha256": sha256_bytes(payload), "bytes": len(payload), "kind": "archive"})
        if zipfile.is_zipfile(io.BytesIO(payload)):
            with zipfile.ZipFile(io.BytesIO(payload)) as zf:
                for member in sorted(zf.namelist()):
                    if member.startswith("__MACOSX/") or Path(member).suffix.lower() not in {".htm", ".html", ".txt"}:
                        continue
                    raw = zf.read(member)
                    text = html_to_text(raw) if Path(member).suffix.lower() in {".htm", ".html"} else raw.decode("utf-8", errors="replace")
                    if corpus_tokens(text):
                        docs.append({"doc_id": f"{source['key']}:{member}", "source": source["key"], "url": zip_url + "#" + quote(member), "text": text})
        elif payload.startswith(b"\x1f\x8b"):
            # The archive labels some single-volume plain-text gzip files "Zipped".
            # Preserve and hash the compressed bytes above, then decode the actual .txt payload.
            with gzip.GzipFile(fileobj=io.BytesIO(payload)) as stream:
                raw = stream.read(50_000_001)
            if len(raw) > 50_000_000:
                raise RuntimeError(f"decompressed source exceeds 50 MB guard: {zip_url}")
            member = Path(urlparse(zip_url).path).name.removesuffix(".gz")
            text = html_to_text(raw) if Path(member).suffix.lower() in {".htm", ".html"} else raw.decode("utf-8", errors="replace")
            if corpus_tokens(text):
                docs.append({"doc_id": f"{source['key']}:{member}", "source": source["key"], "url": zip_url, "text": text})
        else:
            raise RuntimeError(f"unrecognized archive payload (neither ZIP nor gzip): {zip_url}; sha256={sha256_bytes(payload)}")
    else:
        if not page_links:
            raise RuntimeError(f"no chapter pages or zip link discovered for {source['key']}")
        for number, url in enumerate(sorted(page_links), start=1):
            payload = url_fetch(url)
            rel = f"{source['key']}/{safe_basename(url)}"
            raw_path = raw_root / rel
            raw_path.parent.mkdir(parents=True, exist_ok=True); raw_path.write_bytes(payload)
            text = html_to_text(payload)
            raw_manifest.append({"source": source["key"], "url": url, "path": rel, "sha256": sha256_bytes(payload), "bytes": len(payload), "kind": "page"})
            if corpus_tokens(text):
                docs.append({"doc_id": f"{source['key']}:{safe_basename(url)}", "source": source["key"], "url": url, "text": text})
            if number % 50 == 0: time.sleep(0.1)
    if not docs:
        raise RuntimeError(f"no alphabetic source documents extracted for {source['key']}")
    return docs, raw_manifest


def get_wikipedia(target_tokens: int, raw_root: Path) -> tuple[list[dict], list[dict]]:
    docs: list[dict] = []; raw_manifest: list[dict] = []; seen: set[int] = set(); total = 0
    batch = 0
    while total < target_tokens and batch < 400:
        batch += 1
        params = {"action": "query", "generator": "random", "grnnamespace": "0", "grnfilterredir": "nonredirects", "grnlimit": "10",
                  "prop": "revisions", "rvlimit": "1", "rvprop": "ids|content", "rvslots": "main",
                  "format": "json", "formatversion": "2", "maxlag": "5"}
        url = "https://en.wikipedia.org/w/api.php?" + urlencode(params)
        payload = url_fetch(url)
        raw_path = raw_root / "wikipedia_api" / f"batch-{batch:04d}.json"
        raw_path.parent.mkdir(parents=True, exist_ok=True); raw_path.write_bytes(payload)
        raw_manifest.append({"source": "en.wikipedia.org", "url": url, "path": str(raw_path.relative_to(raw_root)), "sha256": sha256_bytes(payload), "bytes": len(payload), "kind": "api_response"})
        data = json.loads(payload)
        if "error" in data:
            raise RuntimeError(f"Wikipedia API returned an error in batch {batch}: {json.dumps(data['error'], ensure_ascii=False)}")
        if data.get("warnings"):
            raise RuntimeError(f"Wikipedia API returned request warnings in batch {batch}: {json.dumps(data['warnings'], ensure_ascii=False)}")
        for page in data.get("query", {}).get("pages", []):
            pageid = int(page.get("pageid", -1))
            title = str(page.get("title", ""))
            if pageid < 0 or pageid in seen or any(term in title.lower() for term in TITLE_EXCLUSIONS):
                continue
            seen.add(pageid)
            revisions = page.get("revisions", [])
            if not revisions:
                continue
            revision = revisions[0].get("revid")
            wikitext = revisions[0].get("slots", {}).get("main", {}).get("content", "")
            if not revision or not wikitext:
                continue
            text = wikipedia_wikitext_to_text(str(wikitext))
            words = corpus_tokens(text)
            if not words: continue
            remaining = target_tokens - total
            if len(words) > remaining:
                # Fixed corpus floor: truncate only the final page at an alphabetic token boundary.
                selected = words[:remaining]
                text = " ".join(selected)
                words = selected
            total += len(words)
            docs.append({"doc_id": f"wikipedia:{pageid}:{revision}", "source": "wikipedia_general_encyclopedia",
                         "pageid": pageid, "revision_id": revision, "title": title,
                         "url": "https://en.wikipedia.org/wiki/" + quote(title.replace(" ", "_")), "text": text})
            if total >= target_tokens: break
        time.sleep(WIKIPEDIA_MIN_INTERVAL_SECONDS)
    if total < target_tokens:
        raise RuntimeError(f"Wikipedia acquisition gate failed: {total} < {target_tokens} tokens after {batch} batches")
    return docs, raw_manifest


def random_documents(wiki_docs: list[dict], seed: int) -> list[dict]:
    source_tokens = [corpus_tokens(d["text"]) for d in wiki_docs]
    length_pool = np.asarray([len(token) for tokens in source_tokens for token in tokens], dtype=np.int64)
    if length_pool.size == 0:
        raise RuntimeError("cannot construct the random-string control from an empty token corpus")
    observed_lengths = set(map(int, length_pool.tolist()))
    rng = np.random.Generator(np.random.PCG64(seed))
    alphabet = np.array(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    docs = []
    for i, tokens in enumerate(source_tokens):
        lengths = rng.choice(length_pool, size=len(tokens), replace=True)
        words = ["".join(rng.choice(alphabet, size=int(word_length))) for word_length in lengths]
        # Sample each token length from the pooled English token-length distribution;
        # letters are independent uniform A–Z draws. Preserve page-level token counts.
        text = " ".join(words)
        random_tokens = corpus_tokens(text)
        if len(random_tokens) != len(tokens) or any(len(token) not in observed_lengths for token in random_tokens):
            raise RuntimeError(f"random-string token count or length-support check failed for document {i}")
        docs.append({"doc_id": f"random:{i:05d}", "source": "uniform_random_letters",
                     "matched_wikipedia_doc_id": wiki_docs[i]["doc_id"],
                     "matched_token_count": len(tokens), "text": text})
    return docs


def zone_hist(docs: list[dict]) -> tuple[np.ndarray, list[dict]]:
    hist = np.zeros(10, dtype=np.int64); doc_rows = []
    for d in docs:
        counts = np.zeros(10, dtype=np.int64)
        words = corpus_tokens(d["text"])
        for word in words: counts[aq_zone(word)] += 1
        hist += counts
        doc_rows.append({"doc_id": d["doc_id"], "source": d["source"], "n_tokens": int(counts.sum()),
                         "zone_counts": counts.tolist(), "url": d.get("url", "")})
    return hist, doc_rows


def smooth_distribution(hist: np.ndarray) -> np.ndarray:
    # Alphabetic tokens cannot yield zone 0; zone zero is omitted from the estimand and reported separately.
    vals = hist[1:10].astype(float) + 0.5
    return vals / vals.sum()


def kl_divergence(p: np.ndarray, q: np.ndarray) -> float:
    return float(np.sum(p * np.log(p / q)))


def permute_document_labels(kh_docs: list[dict], wiki_docs: list[dict], observed_kl: float, seed: int, nperm: int = 10000) -> dict:
    all_docs = kh_docs + wiki_docs
    labels = np.array([1] * len(kh_docs) + [0] * len(wiki_docs), dtype=np.uint8)
    doc_hists = []
    lengths = []
    for d in all_docs:
        words = corpus_tokens(d["text"])
        h = np.zeros(9, dtype=np.int64)
        for w in words: h[aq_zone(w) - 1] += 1
        doc_hists.append(h); lengths.append(len(words))
    H = np.stack(doc_hists)
    # Quintile bins of document length. Shuffle labels only within a bin, preserving cluster size structure.
    edges = np.unique(np.quantile(lengths, [0, .2, .4, .6, .8, 1.0], method="nearest"))
    if len(edges) < 3:
        strata = np.zeros(len(lengths), dtype=int)
    else:
        strata = np.digitize(lengths, edges[1:-1], right=True)
    strata_ix = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    rng = np.random.Generator(np.random.PCG64(seed))
    exceed = 0; null = np.empty(nperm, dtype=float)
    for r in range(nperm):
        perm_labels = labels.copy()
        for idx in strata_ix:
            perm_labels[idx] = rng.permutation(perm_labels[idx])
        hp = H[perm_labels == 1].sum(axis=0)
        hq = H[perm_labels == 0].sum(axis=0)
        value = kl_divergence((hp + .5) / (hp.sum() + 4.5), (hq + .5) / (hq.sum() + 4.5))
        null[r] = value
        exceed += value >= observed_kl - 1e-15
    return {"permutations": nperm, "seed": seed, "strata_count": len(strata_ix),
            "p_one_sided": (exceed + 1) / (nperm + 1),
            "null_mean_kl": float(null.mean()), "null_95": [float(np.quantile(null, .025)), float(np.quantile(null, .975))],
            "null_max": float(null.max())}


def document_cluster_bootstrap_kl(kh_doc_rows: list[dict], wiki_doc_rows: list[dict],
                                  seed: int, nboot: int = 10000) -> dict:
    """Resample documents independently within each corpus and recompute smoothed KL."""
    kh = np.stack([np.asarray(row["zone_counts"], dtype=np.int64)[1:10] for row in kh_doc_rows])
    wiki = np.stack([np.asarray(row["zone_counts"], dtype=np.int64)[1:10] for row in wiki_doc_rows])
    if len(kh) < 2 or len(wiki) < 2:
        raise RuntimeError("document-cluster bootstrap requires at least two documents per corpus")
    rng = np.random.Generator(np.random.PCG64(seed))
    values = np.empty(nboot, dtype=np.float64)
    for i in range(nboot):
        kh_draw = kh[rng.integers(0, len(kh), size=len(kh))].sum(axis=0)
        wiki_draw = wiki[rng.integers(0, len(wiki), size=len(wiki))].sum(axis=0)
        p = (kh_draw + 0.5) / (kh_draw.sum() + 4.5)
        q = (wiki_draw + 0.5) / (wiki_draw.sum() + 4.5)
        values[i] = kl_divergence(p, q)
    return {"replicates": nboot, "seed": seed,
            "resampling_unit": "documents sampled with replacement independently within each corpus",
            "percentile_ci95_nats": [float(np.quantile(values, .025)), float(np.quantile(values, .975))]}


def pn_exact_test() -> dict:
    names = ("ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE")
    lengths = tuple(map(len, names))
    pairs = ((0, 9), (1, 8), (2, 7), (3, 6), (4, 5))
    observed = sum(lengths[a] + lengths[b] == 8 for a, b in pairs)
    favorable = 0; total = 0
    # Exact exhaustive permutation of ten distinct digit names over ten fixed digit labels.
    for assignment in itertools.permutations(lengths):
        total += 1
        score = 0
        for a, b in pairs:
            score += assignment[a] + assignment[b] == 8
        favorable += score >= observed
    return {"observed_pair_count": observed, "favorable_assignments": favorable,
            "all_assignments": total, "exact_p": favorable / total,
            "permutation_model": "uniform assignment of the ten observed English digit names to fixed digit labels"}


def save_jsonl(path: Path, docs: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in docs: f.write(json.dumps(row, ensure_ascii=False) + "\n")


def smoke_run(out: Path) -> None:
    synthetic = [
        {"doc_id": "s1", "source": "theory", "text": "SEPHIROTH PATHS LETTERS NUMBER CREATION" * 20},
        {"doc_id": "s2", "source": "theory", "text": "KABBALAH GEMATRIA LIGHT VESSELS REPAIR" * 20},
    ]
    wiki = [{"doc_id": f"w{i}", "source": "wiki", "text": t * 100} for i, t in enumerate(("river mountain forest", "history language city", "computer science energy"))]
    randoms = random_documents(wiki, RANDOM_SEED)
    khh, khrows = zone_hist(synthetic); wh, wrows = zone_hist(wiki); rh, rrows = zone_hist(randoms)
    p = smooth_distribution(khh); q = smooth_distribution(wh)
    perm = permute_document_labels(synthetic, wiki, kl_divergence(p, q), RANDOM_SEED, nperm=100)
    bootstrap = document_cluster_bootstrap_kl(khrows, wrows, RANDOM_SEED + 1, nboot=100)
    summary = {"confirmatory": False, "synthetic_only": True, "AQ_example": {"UNITY": aq_zone("UNITY"), "alphabetic_zone0_reachable": False},
               "zone0_counts": {"theory": int(khh[0]), "wiki": int(wh[0]), "random": int(rh[0])},
               "random_control_token_counts_match_wikipedia": [len(corpus_tokens(d["text"])) for d in randoms] == [len(corpus_tokens(d["text"])) for d in wiki],
               "synthetic_kl": kl_divergence(p, q), "smoke_document_cluster_bootstrap": bootstrap,
               "smoke_permutation": perm, "pn_exact": pn_exact_test(),
               "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/branch2")
    ap.add_argument("--smoke", action="store_true", help="synthetic, non-confirmatory method smoke test")
    args = ap.parse_args(); out = Path(args.out)
    if args.smoke:
        smoke_run(out); return
    raw_root = out / "source_snapshot"
    raw_root.mkdir(parents=True, exist_ok=True)
    kh_docs: list[dict] = []; raw_manifest: list[dict] = []
    for source in SOURCES:
        docs, manifest = extract_source(source, raw_root)
        kh_docs.extend(docs); raw_manifest.extend(manifest)
    kh_words = sum(len(corpus_tokens(d["text"])) for d in kh_docs)
    if kh_words < MIN_KH_TOKENS:
        raise RuntimeError(f"registered theory-laden corpus gate failed: {kh_words} < {MIN_KH_TOKENS}; no source substitutions permitted")
    wiki_docs, wiki_manifest = get_wikipedia(TARGET_WIKI_TOKENS, raw_root)
    raw_manifest.extend(wiki_manifest)
    rand_docs = random_documents(wiki_docs, RANDOM_SEED)

    # Freeze and hash all corpus inputs before the first AQ calculation.
    (out / "corpus_inputs").mkdir(parents=True, exist_ok=True)
    corpus_paths = {
        "theory_laden": out / "corpus_inputs" / "theory_laden_documents.jsonl",
        "wikipedia": out / "corpus_inputs" / "wikipedia_documents.jsonl",
        "random_strings": out / "corpus_inputs" / "random_string_documents.jsonl",
    }
    save_jsonl(corpus_paths["theory_laden"], kh_docs)
    save_jsonl(corpus_paths["wikipedia"], wiki_docs)
    save_jsonl(corpus_paths["random_strings"], rand_docs)
    corpus_input_manifest = {key: {"path": str(path.relative_to(out)), "sha256": sha256_file(path), "bytes": path.stat().st_size}
                             for key, path in corpus_paths.items()}
    (out / "source_manifest.json").write_text(json.dumps({"retrieved_at_utc": RETRIEVED,
                                                           "bibliographic_attribution": SOURCE_METADATA,
                                                           "reuse_terms_note": "Text is attributed to the cited author and edition. No reuse license is inferred from archive availability; the source URLs and retrieved bytes are preserved for provenance.",
                                                           "sources": raw_manifest,
                                                           "frozen_corpus_inputs": corpus_input_manifest}, indent=2) + "\n", encoding="utf-8")

    kh_hist, kh_doc_rows = zone_hist(kh_docs)
    wiki_hist, wiki_doc_rows = zone_hist(wiki_docs)
    rand_hist, rand_doc_rows = zone_hist(rand_docs)
    p = smooth_distribution(kh_hist); q = smooth_distribution(wiki_hist); r = smooth_distribution(rand_hist)
    observed_kl = kl_divergence(p, q)
    perm = permute_document_labels(kh_docs, wiki_docs, observed_kl, RANDOM_SEED, nperm=10000)
    cluster_bootstrap = document_cluster_bootstrap_kl(kh_doc_rows, wiki_doc_rows, RANDOM_SEED + 1, nboot=10000)
    pn = pn_exact_test()

    with gzip.open(out / "token_aq_records.csv.gz", "wt", newline="", encoding="utf-8") as f:
        writer = csv.writer(f); writer.writerow(["corpus", "source", "doc_id", "token_index", "token", "aq_sum", "zone"])
        for corpus, docs in (("kabbalah_hermetic", kh_docs), ("general_encyclopedia", wiki_docs), ("uniform_random", rand_docs)):
            for d in docs:
                for index, token in enumerate(corpus_tokens(d["text"])):
                    value = aq_value(token); writer.writerow([corpus, d["source"], d["doc_id"], index, token, value, digital_root(value)])
    with (out / "document_zone_counts.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["corpus", "doc_id", "source", "n_tokens", "zone_counts", "url"])
        writer.writeheader()
        for corpus, docs in (("kabbalah_hermetic", kh_doc_rows), ("general_encyclopedia", wiki_doc_rows), ("uniform_random", rand_doc_rows)):
            for d in docs:
                writer.writerow({"corpus": corpus, **{k: d[k] for k in ("doc_id", "source", "n_tokens", "url")},
                                 "zone_counts": json.dumps(d["zone_counts"])})
    summary = {
        "branch": 2, "protocol_version": "1.7", "confirmatory": True,
        "retrieved_at_utc": RETRIEVED,
        "counts": {"theory_laden_tokens": int(kh_hist.sum()), "general_encyclopedia_tokens": int(wiki_hist.sum()),
                   "random_strings": int(rand_hist.sum()), "theory_laden_documents": len(kh_docs),
                   "wikipedia_documents": len(wiki_docs)},
        "zone_counts": {"kabbalah_hermetic": kh_hist.tolist(), "general_encyclopedia": wiki_hist.tolist(), "uniform_random": rand_hist.tolist()},
        "zone_probabilities_1_to_9_smoothed": {"kabbalah_hermetic": p.tolist(), "general_encyclopedia": q.tolist(), "uniform_random": r.tolist()},
        "zone0_structural_zero": True,
        "primary_kl_kh_vs_wikipedia_nats": observed_kl,
        "primary_document_label_permutation": perm,
        "primary_kl_document_cluster_bootstrap": cluster_bootstrap,
        "random_string_kl_vs_wikipedia_nats": kl_divergence(r, q),
        "source_specific_kl": {}, "pn_exact_test": pn,
        "interpretive_limits": ["A significant corpus KL is compatible with genre, translation, tokenization, and letter-frequency effects.",
                                "The Base-36 digital root of alphabetic tokens is equivalent modulo 9 to A=1 through Z=26.",
                                "The digit-name permutation is an exchangeability model, not a cosmic probability."],
        "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
        "mwparserfromhell": mwparserfromhell.__version__,
        "input_sha256": {"script": sha256_file(Path(__file__)),
                         "preregistration": sha256_file(Path(__file__).with_name("PREREGISTRATION.md")) if Path(__file__).with_name("PREREGISTRATION.md").exists() else None},
    }
    # Source-specific distributions are descriptive and preserve all source identities.
    for source in SOURCES:
        docs = [d for d in kh_docs if d["source"] == source["key"]]
        hist, _ = zone_hist(docs)
        summary["source_specific_kl"][source["key"]] = {"tokens": int(hist.sum()), "kl_vs_wikipedia_nats": kl_divergence(smooth_distribution(hist), q), "zone_counts": hist.tolist()}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    report = ["# Branch 2 results", "", f"Retrieved: {RETRIEVED}", "",
              f"Theory-laden source tokens: {kh_hist.sum():,}; general-encyclopedia tokens: {wiki_hist.sum():,}; random strings: {rand_hist.sum():,}.",
              "", "## Primary comparison", "",
              f"Smoothed `D_KL(Kabbalah/Hermetic || Wikipedia)` = **{observed_kl:.6f} nats**; document-label permutation p = **{perm['p_one_sided']:.5f}** (10,000 permutations; {perm['strata_count']} length strata); document-cluster bootstrap 95% CI = **[{cluster_bootstrap['percentile_ci95_nats'][0]:.6f}, {cluster_bootstrap['percentile_ci95_nats'][1]:.6f}] nats**.",
              "", f"PN exact permutation: {pn['favorable_assignments']:,}/{pn['all_assignments']:,} = **{pn['exact_p']:.8f}**.",
              "", "The Wikipedia set is a random general-encyclopedia sample, not neutral language. The digit-name result addresses only the registered name-label exchangeability model. See the snapshot, token records, source manifest, and JSON summary for full evidence.", ""]
    (out / "REPORT.md").write_text("\n".join(report), encoding="utf-8")
    sums = []
    for path in sorted(p for p in out.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt"):
        sums.append(f"{sha256_file(path)}  {path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(json.dumps({"confirmatory": True, "counts": summary["counts"], "kl": observed_kl, "permutation_p": perm["p_one_sided"], "pn_p": pn["exact_p"]}, indent=2))


if __name__ == "__main__":
    main()
