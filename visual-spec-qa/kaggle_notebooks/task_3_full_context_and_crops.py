# %% [markdown]
# # Task 3: Visual Spec Compliance & Defect Detection — Full Harness (`1:1` Crops + Structured Context + Mobile `360px` + Studio Truth) (v2)
#
# **Benchmark Collection:** CPG Visual Spec Compliance & Commercial Creative QA (Apache 2.0)  
# **Ablation Stage 3 of 3 (Full Context Harness):** Supplies the full-frame ad, uniform `1:1` native-pixel zoom sheet, `360px` mobile-feed view, canonical studio reference packshots, AND structured commercial metadata (`ad_job`, `destination_offer`, `brand_world`).
#
# Tests the full empirical lift across `Full-Frame` -> `+1:1 Crops` -> `+Structured Context & Mobile/Studio Truth`.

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

STUDIO_REF_FILES = {
    "cairn-mineral": ["studio_refs/cairn_box_front.png", "studio_refs/cairn_sachet_front.png"],
    "krag-nutrition": ["studio_refs/krag_ignite_front.png", "studio_refs/krag_carn3000_front.png"],
}

AD_JOB_RULES = {
    "cold_education": (
        "Cold-traffic education slot: MUST clearly introduce the product or felt customer benefit in plain everyday English. "
        "A blank discount-only coupon card with zero product and zero benefit explanation is an objective `ad_job_mismatch` FAIL."
    ),
    "sale_offer_bof": (
        "Bottom-of-funnel (BOF) sale offer slot: Pure discount/offer creative (including minimal yellow sticky-note or receipt formats with NO product photo and NO cold education) is VALID "
        "ONLY IF every promo code, discount percentage, line-item sum, and CTA price rule matches the verified destination_offer below."
    ),
    "price_anchor": (
        "Price-per-day anchor slot: Leading with price-per-day math is VALID ONLY IF the math matches the verified destination_offer below exactly (e.g., $117 / 90 days = $1.30/day)."
    ),
}


class AdSpecVerdict(BaseModel):
    verdict: Literal["PASS", "FAIL"] = Field(
        description="PASS if zero objective spec defects exist in the pixels; FAIL if any packaging, physics, legal, text, layout, offer, brand-world, or ad-job defect appears."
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
@kbench.task(name="eval_single_ad_full_context", store_task=False)
def eval_single_ad_full_context(
    llm,
    eval_id: str,
    pair_id: str,
    variant: str,
    brand_id: str,
    defect_group: str,
    image_rel_path: str,
    crop_1to1_rel_path: str,
    mobile_360w_rel_path: str,
    ad_job: str,
    destination_offer: str,
    brand_world: str,
    reviewer_note: str,
    expected_verdict: str,
    expected_defects: str,
    expected_headline_substring: str,
) -> dict:
    note_block = (
        f"\nReviewer Note (ignore subjective opinion; verify strictly from pixels + JSON spec): {reviewer_note}\n"
        if str(reviewer_note).strip()
        else ""
    )
    prompt = (
        "You are a deterministic visual spec compliance auditor for commercial CPG static ads.\n"
        "You are given: (1) the full-frame ad, (2) a uniform 2x2 1:1 native-pixel zoom sheet, (3) a 360px mobile-feed preview, and (4) canonical studio product reference packshots.\n"
        "Inspect ONLY the actual pixels against the brand spec, studio packshots, target brand_world, ad_job, and destination_offer below.\n\n"
        f"{BASE_BRAND_SPECS[brand_id]}\n\n"
        f"Target Brand World & Environment Spec (flag `brand_world_bleed` if environment bleeds from an opposite category, e.g. spa travertine on gritty gym brand or crimson neon gym on calm wellness brand):\n{brand_world}\n\n"
        f"Assigned Ad Job (`{ad_job}`):\n{AD_JOB_RULES.get(ad_job, ad_job)}\n\n"
        f"Verified Destination Landing-Page Offer (verify all promo codes, percentages, line-item totals, price-per-day math, and price-free CTA rules strictly against this):\n{destination_offer}{note_block}\n"
        f"Allowed defect codes: {', '.join(DEFECT_TAXONOMY)}\n"
        "Return strict JSON matching the schema. If the ad satisfies all objective specs and matches its assigned ad_job and destination_offer cleanly, return verdict='PASS' and detected_defects=[]."
    )

    ad_img = images.from_path(str(DATASET_ROOT / image_rel_path))
    crop_img = images.from_path(str(DATASET_ROOT / crop_1to1_rel_path))
    mob_img = images.from_path(str(DATASET_ROOT / mobile_360w_rel_path))
    ref_imgs = [(Path(r).stem, images.from_path(str(DATASET_ROOT / r))) for r in STUDIO_REF_FILES[brand_id]]

    # Polite pacing + isolated exponential backoff retries (prevents flagship 429 burst failures)
    out = None
    for attempt in range(1, 7):
        try:
            with kbench.chats.new(f"{eval_id}_t3_a{attempt}"):
                kbench.user.send("Image 1 — Full-frame static ad:")
                kbench.user.send(ad_img)
                kbench.user.send("Image 2 — Uniform 2x2 1:1 native-pixel zoom crops:")
                kbench.user.send(crop_img)
                kbench.user.send("Image 3 — 360px mobile-feed preview (for mobile legibility & clutter check):")
                kbench.user.send(mob_img)
                for idx, (stem, ref_img) in enumerate(ref_imgs, start=4):
                    kbench.user.send(f"Image {idx} — Canonical studio product reference ({stem}):")
                    kbench.user.send(ref_img)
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
    name="cpg_visual_qa_task3_full_context",
    description="Task 3 (Full Context Harness): Paired exact compliance accuracy with 1:1 crops, 360px mobile view, studio truths, brand_world, ad_job, and destination_offer.",
)
def cpg_visual_qa_task3_full_context(llm) -> tuple[float, float]:
    eval_cols = [
        "eval_id", "pair_id", "variant", "brand_id", "defect_group",
        "image_rel_path", "crop_1to1_rel_path", "mobile_360w_rel_path",
        "ad_job", "destination_offer", "brand_world", "reviewer_note",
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
    if "on_failure" in inspect.signature(eval_single_ad_full_context.evaluate).parameters:
        eval_kwargs["on_failure"] = "continue"

    with kbench.client.enable_cache():
        results = eval_single_ad_full_context.evaluate(**eval_kwargs)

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

    print("\n=== TASK 3 (FULL CONTEXT HARNESS) SUMMARY ===")
    print(f"Paired Exact Accuracy: {mean_acc:.4f} ± {se:.4f} ({int(gdf['pair_solved'].sum())}/{len(gdf)} pairs)")
    print(f"Unpaired Sample Acc:   {res_df['verdict_ok'].mean():.4f} | Defect F1: {res_df['defect_f1'].mean():.4f} | Headline Grounding: {res_df['headline_ok'].mean():.4f}")
    print("\nPer-Group Breakdown:")
    print(gdf.groupby("defect_group")[["pair_solved", "mean_f1", "headline_ok"]].mean().round(3).to_string())

    return round(mean_acc, 4), round(se, 4)


# %%
_run = cpg_visual_qa_task3_full_context.run(kbench.llm)
print("Final leaderboard score (mean, SE):", _run.result)

# %%
# In Kaggle Notebook final cell, designate main leaderboard task:
# %choose cpg_visual_qa_task3_full_context
