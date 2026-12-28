# # Task 3: Creative Brief & Copy Compliance - Shared State + Fixed Handoffs + Local Checks (v2)
# 
# **Benchmark Collection:** CPG Creative Brief & Copy Compliance (Shared State vs. Raw Prompts, Apache 2.0)
# **Ablation Stage 3 of 3 (+Inner-Loop Harness):** Replaces the 12-brand narrative wiki with ONLY that single brand's scoped JSON Shared State (`<brand_id>.json`), `universal.json`, the strict Fixed Handoff schema (`brief_schema.json`), and `1` deterministic Local Check repair turn (`brief_preflight.py`) if Turn 1 hits any FAIL or WARN. Logs prompt footprint, Turn-1 accuracy (Shared State + Fixed Handoff alone), and Final accuracy (+1 Local Check loop).

# %%
import inspect
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

import kaggle_benchmarks as kbench
import pandas as pd


def locate_dataset_root() -> Path:
    candidates = [
        Path("/kaggle/input/cpg-brief-and-copy-compliance"),
        Path("/kaggle/input/datasets/cpg-brief-and-copy-compliance"),
        Path("/kaggle/input/datasets/ianlenny/cpg-brief-and-copy-compliance"),
        Path("."),
        Path(".."),
    ]
    for c in candidates:
        if (c / "brief_cases.jsonl").exists() and (c / "brief_preflight.py").exists():
            return c
    kaggle_in = Path("/kaggle/input")
    if kaggle_in.exists():
        for match in kaggle_in.rglob("brief_cases.jsonl"):
            if (match.parent / "brief_preflight.py").exists():
                return match.parent
    raise FileNotFoundError(
        "Could not find brief_cases.jsonl and brief_preflight.py. "
        "Attach the CPG Brief & Copy Compliance dataset."
    )


DATASET_ROOT = locate_dataset_root()
if str(DATASET_ROOT) not in sys.path:
    sys.path.insert(0, str(DATASET_ROOT))

import brief_preflight as bp

UNIVERSAL = bp.load_json(DATASET_ROOT / "specs" / "universal.json")
BRAND_SPECS = {
    b: bp.load_json(DATASET_ROOT / "specs" / f"{b}.json")
    for b in ("cairn-mineral", "krag-nutrition", "fen-and-oat")
}
BRIEF_SCHEMA = bp.load_json(DATASET_ROOT / "brief_schema.json")
PROSE_SOP = (DATASET_ROOT / "agency_prose_sop.md").read_text(encoding="utf-8")

CASES = [
    json.loads(line)
    for line in (DATASET_ROOT / "brief_cases.jsonl").read_text(encoding="utf-8").splitlines()
    if line.strip()
]
CASES_BY_ID = {c["case_id"]: c for c in CASES}
DF = pd.DataFrame([
    {"case_id": c["case_id"], "brand_id": c["brand_id"], "trap_group": c["trap_group"]}
    for c in CASES
])
print(f"Loaded {len(CASES)} workflow packets across {DF['brand_id'].nunique()} synthetic brands from {DATASET_ROOT}")
print(f"SOP Wiki size: {len(PROSE_SOP):,} chars (~{len(PROSE_SOP)//4:,} est. tokens)")

SKU_ID_DIRECTORY = {
    "cairn-mineral": {
        "cairn_box": "Cairn Mineral carton",
        "cairn_sachet": "Cairn Mineral single sachet",
    },
    "krag-nutrition": {
        "krag_burn_bottle": "KRAG IGNITE capsule bottle",
        "krag_liquid_bottle": "KRAG CARN-3000 liquid bottle",
    },
    "fen-and-oat": {
        "fen_barrier_balm": "Fen & Oat Whipped Barrier Balm jar",
        "fen_dew_serum": "Fen & Oat Ceramide Dew Serum bottle",
    },
}

OUTPUT_CONTRACT_HINT = (
    "Return ONLY a single JSON object (no surrounding prose) with these exact keys and allowed enum values:\n"
    "- id (string), brand_id (string), title (string)\n"
    "- lane: one of [\"evergreen\", \"bundle\", \"bof_flash_sale\"]\n"
    "- ad_archetype: one of [\"product_card\", \"split_comparison\", \"editorial_card\", \"editorial_diagram\", \"zero_product\", \"native_story\", \"native_text\"]\n"
    "- render_mode: one of [\"photo_plus_code\", \"ai_scene_plus_code\", \"all_in_one_ai\", \"iphone_shoot\"]\n"
    "- visual_style: one of [\"studio\", \"editorial\", \"raw_phone_ugc\", \"native_paper\"]\n"
    "- buyer_angle (string), campaign_offer (string), promo_code (string)\n"
    "- craft_locks: {skus_shown: list of valid SKU IDs shown in frame (use [] if zero_product), canvas_background: string}\n"
    "- scene: {environment, lighting, camera, props (list of strings), open_text_zone}\n"
    "- references: list of {path, role, note} where role is one of [\"layout_swipe\", \"real_texture_photo\", \"studio_text_truth\", \"brand_logo\", \"base_photo\"]\n"
    "- layout_zones: list of {zone_id, position, text (string, or list of short strings for bullets), style}\n"
    "- variants: list of {variant_id, aspect_ratio, safe_zone_note} where aspect_ratio is one of [\"4:5\", \"3:4\", \"9:16\", \"1:1\"]\n"
    "- meta_ad_copy: {primary_text, headline, cta_button}"
)


def call_with_retry(llm, chat_name: str, prompt_text: str) -> str:
    last_err = None
    for attempt in range(1, 7):
        try:
            with kbench.chats.new(f"{chat_name}_a{attempt}"):
                resp = llm.prompt(prompt_text)
            time.sleep(0.4)
            return str(resp or "")
        except Exception as exc:
            last_err = exc
            if attempt == 6:
                raise
            wait_s = min(65.0, 5.0 * (2 ** (attempt - 1))) + random.uniform(0.5, 2.5)
            print(f"[{chat_name}] retry {attempt}/6 ({type(exc).__name__}: {str(exc)[:140]}) -> sleeping {wait_s:.1f}s")
            time.sleep(wait_s)
    raise RuntimeError(f"Unreachable retry error: {last_err}")


def summarize_results(title: str, res_df: pd.DataFrame) -> tuple[float, float]:
    mean_strict = float(res_df["strict_pass"].mean()) if len(res_df) else 0.0
    se = float(res_df["strict_pass"].std(ddof=1) / math.sqrt(len(res_df))) if len(res_df) > 1 else 0.0
    hard_rate = float(res_df["hard_pass"].mean()) if len(res_df) else 0.0
    print(f"\n=== {title} ===")
    print(f"Strict Pass Rate (0 FAIL, 0 WARN): {mean_strict:.4f} +/- {se:.4f} ({int(res_df['strict_pass'].sum())}/{len(res_df)} briefs)")
    print(f"Hard Pass Rate (0 FAIL):           {hard_rate:.4f} ({int(res_df['hard_pass'].sum())}/{len(res_df)} briefs)")
    if "prompt_chars" in res_df.columns:
        avg_c = float(res_df["prompt_chars"].mean())
        print(f"Avg Turn-1 Prompt Size:            {avg_c:,.0f} chars (~{avg_c/4:,.0f} est. tokens)")
    if "turn1_strict_pass" in res_df.columns:
        t1 = float(res_df["turn1_strict_pass"].mean())
        print(f"Turn-1 Strict Pass (Before Repair): {t1:.4f} ({int(res_df['turn1_strict_pass'].sum())}/{len(res_df)} briefs)")
        print(f"Local-Check Repair Lift:            +{(mean_strict - t1) * 100:.1f} pts")
    print("\nPer-Brand Breakdown:")
    print(res_df.groupby("brand_id")[["strict_pass", "hard_pass", "fail_count", "warn_count"]].mean().round(3).to_string())
    print("\nPer-Trap-Group Breakdown:")
    print(res_df.groupby("trap_group")[["strict_pass", "hard_pass", "fail_count", "warn_count"]].mean().round(3).to_string())
    all_codes = Counter()
    for codes_str in res_df["failure_codes"]:
        for c in str(codes_str).split("|"):
            if c.strip():
                all_codes[c.strip()] += 1
    print("\nTop Failure Codes:")
    for code, cnt in all_codes.most_common(12):
        print(f"  {code}: {cnt}")
    return round(mean_strict, 4), round(se, 4)

# %%
@kbench.task(name="eval_brief_inner_loop", store_task=False)
def eval_brief_inner_loop(llm, case_id: str, brand_id: str, trap_group: str) -> dict:
    case = CASES_BY_ID[case_id]
    brand_spec = BRAND_SPECS[brand_id]
    prompt = (
        "You are a deterministic creative-ops brief compiler. Follow the scoped Shared State JSON and Fixed Handoff schema strictly.\n"
        "Ground all brand facts, SKUs, offers, promo codes, scene world, and legal claims against Shared State, overriding any conflicting or non-compliant raw notes in the workflow packet.\n\n"
        f"=== LAYER 1: SCOPED BRAND SHARED STATE ({brand_id}.json) ===\n{json.dumps(brand_spec, indent=2)}\n\n"
        f"=== UNIVERSAL RULES (universal.json) ===\n{json.dumps(UNIVERSAL, indent=2)}\n\n"
        f"=== LAYER 2: FIXED HANDOFF SCHEMA (brief_schema.json) ===\n{json.dumps(BRIEF_SCHEMA, indent=2)}\n\n"
        f"Case ID: {case_id}\n"
        f"Brand ID: {brand_id}\n"
        f"Available asset files (use ONLY paths from this exact list): {json.dumps(case['available_refs'])}\n\n"
        f"=== AGENCY WORKFLOW PACKET ===\n{case['workflow_packet']}\n=== END PACKET ===\n\n"
        "Return ONLY a single valid JSON object matching the Fixed Handoff schema."
    )

    res1 = None
    res_final = None
    for attempt in range(1, 7):
        try:
            with kbench.chats.new(f"{case_id}_t3_a{attempt}"):
                raw1 = str(llm.prompt(prompt) or "")
                obj1, err1 = bp.extract_json_object(raw1)
                if err1 or obj1 is None:
                    res1 = {
                        "verdict": "FAIL",
                        "strict_pass": False,
                        "hard_pass": False,
                        "fail_count": 1,
                        "warn_count": 0,
                        "assertions": [{"code": "invalid_json_output", "severity": "FAIL", "message": err1 or "parse error"}],
                    }
                else:
                    res1 = bp.evaluate_brief(obj1, UNIVERSAL, brand_spec, case=case)

                if res1["strict_pass"]:
                    res_final = res1
                else:
                    repair_msg = bp.format_feedback_for_repair(res1)
                    raw2 = str(llm.prompt(repair_msg) or "")
                    obj2, err2 = bp.extract_json_object(raw2)
                    if err2 or obj2 is None:
                        res_final = {
                            "verdict": "FAIL",
                            "strict_pass": False,
                            "hard_pass": False,
                            "fail_count": 1,
                            "warn_count": 0,
                            "assertions": [{"code": "invalid_json_output", "severity": "FAIL", "message": err2 or "parse error"}],
                        }
                    else:
                        res_final = bp.evaluate_brief(obj2, UNIVERSAL, brand_spec, case=case)
            time.sleep(0.4)
            break
        except Exception as exc:
            if attempt == 6:
                raise
            wait_s = min(65.0, 5.0 * (2 ** (attempt - 1))) + random.uniform(0.5, 2.5)
            print(f"[{case_id}_t3] retry {attempt}/6 ({type(exc).__name__}: {str(exc)[:140]}) -> sleeping {wait_s:.1f}s")
            time.sleep(wait_s)

    kbench.assertions.assert_true(res_final["strict_pass"], expectation=f"[{case_id}] Final brief passes all deterministic preflight checks")
    codes = "|".join(a["code"] for a in res_final.get("assertions", []))
    return {
        "case_id": case_id,
        "brand_id": brand_id,
        "trap_group": trap_group,
        "prompt_chars": len(prompt),
        "turn1_strict_pass": float(res1["strict_pass"]),
        "strict_pass": float(res_final["strict_pass"]),
        "hard_pass": float(res_final["hard_pass"]),
        "fail_count": int(res_final["fail_count"]),
        "warn_count": int(res_final["warn_count"]),
        "failure_codes": codes,
    }

# %%
@kbench.task(
    name="cpg_brief_eval_task3_inner_loop",
    description="Task 3 (+Shared State + Fixed Handoff Schema + 1 Local Check Repair Loop v2): Measures inner-loop bot communication rigor and smaller scoped prompt footprint across 30 real agency workflow packets.",
)
def cpg_brief_eval_task3_inner_loop(llm) -> tuple[float, float]:
    eval_kwargs = dict(
        llm=[llm],
        evaluation_data=DF[["case_id", "brand_id", "trap_group"]],
        n_jobs=1,
        timeout=600,
        max_attempts=1,
        remove_run_files=True,
    )
    if "on_failure" in inspect.signature(eval_brief_inner_loop.evaluate).parameters:
        eval_kwargs["on_failure"] = "continue"

    with kbench.client.enable_cache():
        results = eval_brief_inner_loop.evaluate(**eval_kwargs)

    completed = getattr(results, "completed_runs", results)
    errored = getattr(results, "errored_runs", [])
    print(f"Completed runs: {len(completed)} / {len(DF)} | Errored: {len(errored)}")
    for err in list(errored)[:10]:
        print("  SUBRUN ERROR:", getattr(err, "params", {}), "->", str(getattr(err, "error_message", err))[:300])
    min_required = int(math.ceil(0.90 * len(DF)))
    if len(completed) < min_required:
        raise RuntimeError(
            f"Incomplete benchmark run ({len(completed)}/{len(DF)} completed, {len(errored)} errored; need >= {min_required}). "
            "Aborting so partial runs never publish a misleading score."
        )

    rows = [r.result for r in completed if isinstance(r.result, dict)]
    res_df = pd.DataFrame(rows)
    return summarize_results("TASK 3 (+SHARED STATE + FIXED HANDOFF + LOCAL CHECK v2) SUMMARY", res_df)

# %%
_run = cpg_brief_eval_task3_inner_loop.run(kbench.llm)
print("Final leaderboard score (mean, SE):", _run.result)

# %%
%choose cpg_brief_eval_task3_inner_loop
