# %% [markdown]
# # Task 2: Visual Spec Compliance & Defect Detection — Full-Frame + Uniform 1:1 Native Zoom Crops (v2)
#
# **Benchmark Collection:** CPG Visual Spec Compliance & Commercial Creative QA (Apache 2.0)  
# **Ablation Stage 2 of 3 (+1:1 Native Zoom Crops):** Supplies the exact same `60` blinded static ads (`30` Broken-vs.-Fixed pairs) PLUS uniform `2×2` `1:1` native-pixel zoom crop sheets (`900×900`) covering standardized headline, upper SKU/cap, lower packaging label, and right-edge/base zones across every image (zero leakage).
#
# Isolates whether `1:1` native-pixel cropping resolves full-viewport VLM blindness on micro-packaging, caps, hands, and fine text.

# %%
import inspect
import math
import random
import re
import time
from pathlib import Path
from typing import Literal

import kaggle_benchmarks as kbench
import pandas as pd
from kaggle_benchmarks.content_types import images
from pydantic import BaseModel, Field

# %%
def locate_dataset_root() -> Path:
    candidates = [
        Path("/kaggle/input/cpg-visual-spec-compliance-qa"),
        Path("/kaggle/input/datasets/cpg-visual-spec-compliance-qa"),
        Path("./kaggle_dataset"),
        Path("../kaggle_dataset"),
    ]
    for c in candidates:
        if (c / "manifest.csv").exists():
            return c
    kaggle_in = Path("/kaggle/input")
    if kaggle_in.exists():
        for match in kaggle_in.rglob("manifest.csv"):
            return match.parent
    raise FileNotFoundError("Could not find manifest.csv. Attach the CPG Visual Spec Compliance dataset.")


DATASET_ROOT = locate_dataset_root()
DF = pd.read_csv(DATASET_ROOT / "manifest.csv").fillna("")
print(f"Loaded {len(DF)} blinded ads ({DF['pair_id'].nunique()} pairs) from {DATASET_ROOT}")

# %%
DEFECT_TAXONOMY = [
    "garbled_packaging_text",
    "missing_packaging_subtext",
    "packaging_geometry_drift",
    "packaging_badge_drift",
    "clipped_fingers_or_cap",
    "missing_mirror_reflection",
    "bad_sku_scale",
    "floating_product",
    "swapped_callout_arrows",
    "prohibited_fda_disease_claim",
    "banned_em_dash",
    "banned_claim_asterisk",
    "backwards_guarantee_copy",
    "namesake_founder_collision",
    "banned_spec_jargon",
    "wrong_carnitine_caffeine",
    "wrong_ignite_capsule_count",
    "prohibited_meta_weight_promise",
    "high_raw_cta_price",
    "brand_world_bleed",
    "illegible_mobile_handwriting",
    "busy_cluttered_backdrop",
    "obscure_ingredient_jargon",
    "competitor_colorway_bleed",
    "safe_zone_violation",
    "offer_math_mismatch",
    "offer_code_mismatch",
    "ad_job_mismatch",
    "double_time_copy_redundancy",
    "clipped_edge_copy",
]

BASE_BRAND_SPECS = {
    "cairn-mineral": (
        "Brand: Cairn Mineral (Daily Trace Electrolyte liquid sachets).\n"
        "- Palette: Deep Slate Blue (#1B3B5F), Sandstone Amber (#D49A6A), Warm Chalk (#F7F5F0). Forbidden colors: crimson (#D92B2B), neon lime (#8BE03C).\n"
        "- SKUs & Verbatim Labels:\n"
        "  * Box: CAIRN MINERAL | DAILY TRACE ELECTROLYTE | CITRUS SALT | 30 LIQUID SACHETS | DIETARY SUPPLEMENT | NET WT. 15.8 FL OZ (468 ML).\n"
        "  * Sachet: Straight-cut flat top edge with ONE clean right-side tear notch (NEVER jagged serrated sawtooth top). Height must be 0.80x–0.90x carton height. Text: CAIRN MINERAL | CITRUS SALT | 15.6 ML (0.53 FL OZ) | DIETARY SUPPLEMENT.\n"
        "- Hard Facts & Rules: Canonical founder is Dr. Hannah Mercer (never Hannah Miller). No FDA disease claims. No em-dashes (—), no stray claim asterisks (*), no backwards 'No-Return Guarantee', no formulator jargon ('Chelated Osmolytes')."
    ),
    "krag-nutrition": (
        "Brand: Krag Nutrition (High-contrast gym performance stack).\n"
        "- Palette: Obsidian Charcoal (#0E0F13), Forge Crimson (#D92B2B), Signal Amber (#F5A623), White (#FFFFFF).\n"
        "- SKUs & Verbatim Labels:\n"
        "  * IGNITE (stout matte-black bottle, intact flush ribbed black cap): KRAG | IGNITE | THERMOGENIC FORMULA | SOLID signal-amber (#F5A623) pill '60 SERVINGS' with black text | 120 CAPSULES | DIETARY SUPPLEMENT.\n"
        "  * CARN-3000 (tall glossy white bottle, ~1.35x taller & slimmer than IGNITE): KRAG | CARN-3000 | LIQUID L-CARNITINE | SOLID amber 'STIM-FREE' pill | 31 SERVINGS | BLOOD ORANGE | 16 FL OZ (473 ML) | DIETARY SUPPLEMENT.\n"
        "- Hard Facts & Rules: IGNITE has 120 capsules (60 servings), never 60 capsules. CARN-3000 is 100% STIM-FREE (zero caffeine). No quantified weight-loss promises ('Lose 15 lbs'). No obscure Latin botanicals ('Aframomum melegueta', 'Lagerstroemia speciosa'). Never print raw dollar totals inside CTA buttons (lead with % OFF). Keep 9:16 top >10% and bottom >12% clear of UI bars. Handwriting must stay legible at 360px mobile width."
    ),
}


class AdSpecVerdict(BaseModel):
    verdict: Literal["PASS", "FAIL"] = Field(
        description="PASS if zero objective spec defects exist in the pixels; FAIL if any packaging, physics, legal, text, layout, offer, or brand-spec defect appears."
    )
    visible_headline_exact: str = Field(
        description="Exact verbatim headline words visible on the pixels of the image."
    )
    detected_defects: list[str] = Field(
        default_factory=list,
        description="List of defect codes observed strictly in the pixels (empty list if PASS). Use exact codes from the taxonomy.",
    )
    short_reason: str = Field(
        description="One concise factual sentence explaining the exact spec breach or confirming clean compliance."
    )


def _norm_text(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def _defect_f1(expected_codes: list[str], predicted_codes: list[str]) -> float:
    exp_set = {c.strip() for c in expected_codes if c.strip()}
    pred_set = {c.strip() for c in predicted_codes if c.strip() in DEFECT_TAXONOMY}
    if not exp_set and not pred_set:
        return 1.0
    if not exp_set or not pred_set:
        return 0.0
    tp = len(exp_set & pred_set)
    return (2.0 * tp) / (len(exp_set) + len(pred_set))


# %%
@kbench.task(name="eval_single_ad_with_1to1_crops", store_task=False)
def eval_single_ad_with_1to1_crops(
    llm,
    eval_id: str,
    pair_id: str,
    variant: str,
    brand_id: str,
    defect_group: str,
    image_rel_path: str,
    crop_1to1_rel_path: str,
    reviewer_note: str,
    expected_verdict: str,
    expected_defects: str,
    expected_headline_substring: str,
) -> dict:
    note_block = f"\nReviewer Note: {reviewer_note}\n" if str(reviewer_note).strip() else ""
    prompt = (
        "You are a deterministic visual spec compliance auditor for commercial CPG static ads.\n"
        "You are given TWO images of the same ad: (1) the full-frame static ad, and (2) a uniform 2x2 1:1 native-pixel zoom sheet showing micro-labels, caps/edges, headline, and margins.\n"
        "Inspect ONLY the actual pixels shown across both images. Do not guess invisible text.\n"
        "Check strictly for objective spec defects across: micro-packaging text/geometry/badges, optical physics & SKU scale, legal/text red lines, layout/mobile legibility, offer accuracy, and copy truncation/redundancy.\n\n"
        f"{BASE_BRAND_SPECS[brand_id]}{note_block}\n"
        f"Allowed defect codes: {', '.join(DEFECT_TAXONOMY)}\n"
        "Return strict JSON matching the schema. If the ad has zero objective spec breaches, return verdict='PASS' and detected_defects=[]."
    )
    ad_img = images.from_path(str(DATASET_ROOT / image_rel_path))
    crop_img = images.from_path(str(DATASET_ROOT / crop_1to1_rel_path))

    # Polite pacing + isolated exponential backoff retries (prevents flagship 429 burst failures)
    out = None
    for attempt in range(1, 7):
        try:
            with kbench.chats.new(f"{eval_id}_t2_a{attempt}"):
                kbench.user.send("Image 1 — Full-frame static ad:")
                kbench.user.send(ad_img)
                kbench.user.send("Image 2 — Uniform 2x2 1:1 native-pixel zoom crops (headline, upper SKU/cap, lower label, right/base):")
                kbench.user.send(crop_img)
                out = llm.prompt(prompt, schema=AdSpecVerdict)
            break
        except Exception as exc:
            if attempt == 6:
                raise
            wait_s = min(65.0, 5.0 * (2 ** (attempt - 1))) + random.uniform(0.5, 2.5)
            print(f"[{eval_id}] retry {attempt}/6 ({type(exc).__name__}: {str(exc)[:140]}) -> sleeping {wait_s:.1f}s")
            time.sleep(wait_s)
    time.sleep(0.5)

    verdict_ok = out.verdict == expected_verdict
    hl_ok = _norm_text(expected_headline_substring) in _norm_text(out.visible_headline_exact)
    exp_list = [c for c in str(expected_defects).split("|") if c.strip()]
    f1 = _defect_f1(exp_list, out.detected_defects)

    kbench.assertions.assert_equal(expected_verdict, out.verdict, expectation=f"[{eval_id}] Exact PASS/FAIL verdict")
    kbench.assertions.assert_true(hl_ok, expectation=f"[{eval_id}] Visible headline grounded in pixels")
    return {
        "eval_id": eval_id,
        "pair_id": pair_id,
        "variant": variant,
        "defect_group": defect_group,
        "verdict_ok": verdict_ok,
        "headline_ok": hl_ok,
        "defect_f1": round(f1, 4),
        "predicted_verdict": out.verdict,
        "expected_verdict": expected_verdict,
    }


# %%
@kbench.task(
    name="cpg_visual_qa_task2_with_1to1_crops",
    description="Task 2 (+1:1 Native Zoom Crops): Paired exact compliance accuracy across 30 Broken-vs.-Fixed CPG ad pairs with uniform 1:1 crop sheets.",
)
def cpg_visual_qa_task2_with_1to1_crops(llm) -> tuple[float, float]:
    eval_cols = [
        "eval_id", "pair_id", "variant", "brand_id", "defect_group",
        "image_rel_path", "crop_1to1_rel_path", "reviewer_note",
        "expected_verdict", "expected_defects", "expected_headline_substring",
    ]
    eval_kwargs = dict(
        llm=[llm],
        evaluation_data=DF[eval_cols],
        n_jobs=1,
        timeout=600,
        max_attempts=1,
        remove_run_files=True,
    )
    if "on_failure" in inspect.signature(eval_single_ad_with_1to1_crops.evaluate).parameters:
        eval_kwargs["on_failure"] = "continue"

    with kbench.client.enable_cache():
        results = eval_single_ad_with_1to1_crops.evaluate(**eval_kwargs)

    completed = getattr(results, "completed_runs", results)
    errored = getattr(results, "errored_runs", [])
    print(f"Completed runs: {len(completed)} / {len(DF)} | Errored: {len(errored)}")
    for err in list(errored)[:10]:
        print("  SUBRUN ERROR:", getattr(err, "params", {}), "->", str(getattr(err, "error_message", err))[:300])
    min_required = int(math.ceil(0.90 * len(DF)))
    if len(completed) < min_required:
        raise RuntimeError(
            f"Incomplete benchmark run ({len(completed)}/{len(DF)} completed, {len(errored)} errored; need >= {min_required}). "
            "Aborting so partial/rate-limited runs never publish a misleading score."
        )

    rows = [r.result for r in completed if isinstance(r.result, dict)]
    res_df = pd.DataFrame(rows)

    # Paired Exact Scoring across ALL 30 pairs: 1.0 ONLY when BOTH fixed==PASS and broken==FAIL
    group_records: list[dict] = []
    pair_to_group = DF.drop_duplicates("pair_id").set_index("pair_id")["defect_group"].to_dict()
    for pid in sorted(pair_to_group.keys()):
        grp = res_df[res_df["pair_id"] == pid]
        variants = {row["variant"]: row for _, row in grp.iterrows()}
        solved = float(
            "fixed" in variants
            and "broken" in variants
            and variants["fixed"]["verdict_ok"]
            and variants["broken"]["verdict_ok"]
        )
        group_records.append({
            "pair_id": pid,
            "defect_group": pair_to_group[pid],
            "pair_solved": solved,
            "mean_f1": float(grp["defect_f1"].mean()) if len(grp) else 0.0,
            "headline_ok": float(grp["headline_ok"].mean()) if len(grp) else 0.0,
        })

    gdf = pd.DataFrame(group_records)
    mean_acc = float(gdf["pair_solved"].mean()) if len(gdf) else 0.0
    se = float(gdf["pair_solved"].std(ddof=1) / math.sqrt(len(gdf))) if len(gdf) > 1 else 0.0

    print("\n=== TASK 2 (+1:1 NATIVE CROPS) SUMMARY ===")
    print(f"Paired Exact Accuracy: {mean_acc:.4f} ± {se:.4f} ({int(gdf['pair_solved'].sum())}/{len(gdf)} pairs)")
    print(f"Unpaired Sample Acc:   {res_df['verdict_ok'].mean():.4f} | Defect F1: {res_df['defect_f1'].mean():.4f} | Headline Grounding: {res_df['headline_ok'].mean():.4f}")
    print("\nPer-Group Breakdown:")
    print(gdf.groupby("defect_group")[["pair_solved", "mean_f1", "headline_ok"]].mean().round(3).to_string())

    return round(mean_acc, 4), round(se, 4)


# %%
_run = cpg_visual_qa_task2_with_1to1_crops.run(kbench.llm)
print("Final leaderboard score (mean, SE):", _run.result)

# %%
# In Kaggle Notebook final cell, designate main leaderboard task:
# %choose cpg_visual_qa_task2_with_1to1_crops
