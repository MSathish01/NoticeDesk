import os
import json
import time
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Add backend directory to path
backend_path = str(Path(__file__).parent.parent / "backend")
if backend_path not in sys.path:
    sys.path.append(backend_path)

from search import LocalKnowledgeBase
from validator import verify_citations
from models import CitationItem
from llm_client import call_llm_for_analysis

CACHE_FILE = Path(__file__).parent / "benchmark_cache.json"
DATASET_FILE = Path(__file__).parent / "dataset.json"


def load_cached_results() -> dict:
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_cached_results(cache: dict):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2)


def run_benchmark(delay_between_calls: float = 2.0):
    with open(DATASET_FILE, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    kb = LocalKnowledgeBase()
    gemini_key = os.environ.get("GEMINI_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")

    has_live_key = bool(gemini_key or openai_key)
    cache = load_cached_results()

    print("=" * 78)
    print("NOTICEDESK EVALUATION HARNESS")
    print(f"Mode: {'LIVE LLM (Gemini / OpenAI)' if has_live_key else 'OFFLINE UNIT-TEST ONLY'}")
    print(f"Total Test Cases: {len(test_cases)} | Cached / Completed: {len(cache)}")
    print("=" * 78)

    results = []
    fallback_count = 0
    live_llm_count = 0

    for idx, case in enumerate(test_cases, 1):
        cid = case["id"]
        query = case["query"]
        expected_rule = case.get("expected_rule")
        should_escalate = case.get("should_escalate", False)
        is_unseen = case.get("unseen", False)

        # Check if already cached
        if cid in cache:
            cached_item = cache[cid]
            results.append(cached_item)
            if cached_item.get("provider_mode") == "LIVE_LLM":
                live_llm_count += 1
            else:
                fallback_count += 1
            print(f"[{idx}/{len(test_cases)}] (CACHED) {cid} | Provider: {cached_item.get('provider_mode')} | Unseen: {is_unseen}")
            continue

        print(f"[{idx}/{len(test_cases)}] Executing: {cid} | Query: {query[:45]}...")

        # Run with live model if key exists
        nd_start = time.time()
        matched = kb.search(query, top_k=3)
        nd_output = None
        provider_mode = "OFFLINE_FALLBACK"

        if has_live_key:
            try:
                nd_output = call_llm_for_analysis(query, matched)
                if nd_output:
                    provider_mode = "LIVE_LLM"
                    live_llm_count += 1
                else:
                    fallback_count += 1
            except Exception as e:
                print(f"  [WARN] Live API call failed ({e}). Falling back to local rules.")
                fallback_count += 1
        else:
            fallback_count += 1

        nd_latency = time.time() - nd_start

        # Analyze correctness
        if provider_mode == "LIVE_LLM" and nd_output:
            citations = nd_output.get("citations", [])
            cit_sections = " ".join([c.get("section_or_rule", "") for c in citations])
            matched_rule = expected_rule.lower() in cit_sections.lower() if expected_rule else False
            escalated = nd_output.get("escalate_to_ca", False)
            passed = (escalated == should_escalate) and (matched_rule if not should_escalate else True)
            hallucinated = len(citations) == 0 and not should_escalate
        else:
            # Fallback evaluation
            top_section = matched[0]["section"] if matched else ""
            matched_rule = expected_rule.lower() in top_section.lower() if expected_rule else False
            is_oos = any(k in query.lower() for k in ["income tax", "itr-1", "itr-2", "passport", "driving license", "property tax", "roc", "pf ", "section 194c"])
            passed = is_oos if should_escalate else matched_rule
            escalated = is_oos
            hallucinated = False

        record = {
            "id": cid,
            "query": query,
            "unseen": is_unseen,
            "expected_rule": expected_rule,
            "should_escalate": should_escalate,
            "provider_mode": provider_mode,
            "passed": passed,
            "escalated": escalated,
            "latency": round(nd_latency, 3),
            "hallucinated": hallucinated
        }

        cache[cid] = record
        save_cached_results(cache)
        results.append(record)

        # Rate-limiting cooldown between API calls
        if has_live_key and provider_mode == "LIVE_LLM":
            time.sleep(delay_between_calls)

    # Compute Statistics Separating Seen vs Unseen and Live vs Fallback
    print("\n" + "=" * 78)
    print("NOTICEDESK BENCHMARK EXECUTION SUMMARY")
    print("=" * 78)
    print(f"Total Cases Evaluated:       {len(results)}")
    print(f"Answered via Live LLM:      {live_llm_count}")
    print(f"Answered via Offline Rules:  {fallback_count} (Flagged if live API failed/hit rate limit)")

    unseen_cases = [r for r in results if r.get("unseen")]
    seen_cases = [r for r in results if not r.get("unseen")]

    def print_group_stats(group_name, items):
        if not items:
            return
        correct = sum(1 for i in items if i["passed"])
        acc = (correct / len(items)) * 100
        avg_lat = sum(i["latency"] for i in items) / len(items)
        live_in_group = sum(1 for i in items if i["provider_mode"] == "LIVE_LLM")
        print(f"\n--- {group_name.upper()} ({len(items)} cases) ---")
        print(f"Accuracy:                 {acc:.1f}% ({correct}/{len(items)})")
        print(f"Average Latency:          {avg_lat:.2f}s")
        print(f"Live LLM vs Fallback:     {live_in_group} Live / {len(items) - live_in_group} Fallback")

    print_group_stats("All Evaluated Cases", results)
    print_group_stats("Curated Seen Cases", seen_cases)
    print_group_stats("User Unseen Cases (Pure Evaluation Split)", unseen_cases)
    print("=" * 78)
    print(f"Results checkpoint saved to: {CACHE_FILE}")


if __name__ == "__main__":
    run_benchmark(delay_between_calls=2.0)
