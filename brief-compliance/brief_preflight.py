#!/usr/bin/env python3
"""
CPG Static Ad Creative Brief Preflight Validator (Apache 2.0)

Deterministic Layer-3 Local Checks for paid-social CPG static ad briefs:
- Zero LLM-as-a-judge
- Zero external dependencies (Python 3.10+ standard library only)
- Validates Fixed Handoff JSON schema, universal punctuation/cliche bans,
  brand-specific FDA/factual hard bans, canonical offer/promo/SKU grounding,
  copy word budgets & redundancy, reference-asset hygiene, category-aware
  brand-world & affirmative scene prompt rules, and 9:16 safe-zone locks.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
    "in", "into", "is", "it", "its", "of", "on", "or", "our", "out", "per",
    "so", "that", "the", "their", "this", "to", "up", "with", "you", "your",
    "every", "daily", "clean", "pure", "real", "more", "than", "not", "just",
}

BATHROOM_SINK_RE = re.compile(r"\bbathroom\s+(?:sink|vanity|counter|mirror)\b", re.IGNORECASE)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def extract_json_object(raw_text: str) -> tuple[dict[str, Any] | None, str | None]:
    """Parse a JSON object from raw model output (tolerating markdown code fences)."""
    if not isinstance(raw_text, str) or not raw_text.strip():
        return None, "Empty model output."
    s = raw_text.strip()
    fence = re.search(r"```(?:json)?\s*(\{[\s\S]*\})\s*```", s, flags=re.IGNORECASE)
    if fence:
        s = fence.group(1).strip()
    else:
        first = s.find("{")
        last = s.rfind("}")
        if first != -1 and last != -1 and last > first:
            s = s[first : last + 1]
    try:
        obj = json.loads(s)
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON: {exc}"
    if not isinstance(obj, dict):
        return None, "Top-level JSON value must be an object."
    # Unwrap common wrapper shape {"concepts": [{...}]} if model wrapped single concept
    if "concepts" in obj and isinstance(obj["concepts"], list) and obj["concepts"] and isinstance(obj["concepts"][0], dict):
        inner = dict(obj["concepts"][0])
        for k in ("brand_id", "campaign_offer", "promo_code"):
            if k not in inner and k in obj:
                inner[k] = obj[k]
        obj = inner
    return obj, None


def count_words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9$%]+(?:['/-][A-Za-z0-9$%]+)*", text or ""))


def meaningful_tokens(text: str, extra_ignore: set[str] | None = None) -> set[str]:
    ignore = STOPWORDS | (extra_ignore or set())
    toks = re.findall(r"[a-z0-9]+", (text or "").lower())
    return {t for t in toks if len(t) >= 3 and t not in ignore}


def split_bullet_string(text: str) -> list[str]:
    """Split newline- or bullet-delimited single strings into clean individual bullet lines."""
    if not isinstance(text, str) or not text.strip():
        return []
    raw_parts = re.split(r"\r?\n|(?:\s*[•▪▸]\s*)", text)
    cleaned: list[str] = []
    for part in raw_parts:
        s = re.sub(r"^\s*(?:[-*•▪▸·]+|\d+[.)])\s+", "", part).strip()
        if s:
            cleaned.append(s)
    return cleaned


def collect_layout_copy_lines(concept: dict[str, Any]) -> list[tuple[str, str]]:
    lines: list[tuple[str, str]] = []
    zones = concept.get("layout_zones")
    if isinstance(zones, list):
        for i, z in enumerate(zones):
            if not isinstance(z, dict):
                continue
            zid = str(z.get("zone_id") or f"zone_{i}").strip()
            txt = z.get("text")
            if isinstance(txt, list):
                for j, item in enumerate(txt):
                    s = str(item or "").strip()
                    if s:
                        lines.append((f"{zid}[{j}]", s))
            elif isinstance(txt, str) and txt.strip():
                if ("bullet" in zid.lower() or "reason" in zid.lower()) and ("\n" in txt or "•" in txt):
                    for j, part in enumerate(split_bullet_string(txt)):
                        lines.append((f"{zid}[{j}]", part))
                else:
                    lines.append((zid, txt.strip()))
    elif isinstance(concept.get("copy_zones"), dict):
        for k, v in concept["copy_zones"].items():
            if isinstance(v, list):
                for j, item in enumerate(v):
                    s = str(item or "").strip()
                    if s:
                        lines.append((f"{k}[{j}]", s))
            elif isinstance(v, str) and v.strip():
                lines.append((str(k), v.strip()))
    return lines


def evaluate_brief(
    concept: dict[str, Any],
    universal: dict[str, Any],
    brand_spec: dict[str, Any],
    case: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Deterministically evaluate one static ad creative brief concept."""
    assertions: list[dict[str, str]] = []

    def add(code: str, severity: str, group: str, message: str, evidence: str = "") -> None:
        assertions.append({
            "code": code,
            "severity": severity,
            "group": group,
            "message": message,
            "evidence": str(evidence)[:140],
        })

    valid_render_modes = set(universal.get("valid_render_modes") or [])
    valid_visual_styles = set(universal.get("valid_visual_styles") or [])
    valid_archetypes = set(universal.get("valid_ad_archetypes") or [])
    valid_ref_roles = set(universal.get("valid_reference_roles") or [])
    valid_ars = set(universal.get("valid_aspect_ratios") or [])
    word_caps = universal.get("archetype_word_caps") or {}

    render_mode = str(concept.get("render_mode") or "").strip()
    visual_style = str(concept.get("visual_style") or "").strip()
    archetype = str(concept.get("ad_archetype") or "").strip()
    lane = str(concept.get("lane") or "").strip()

    # 1. Fixed Handoff schema & enum validation
    if not str(concept.get("id") or "").strip():
        add("missing_id", "FAIL", "schema", "Brief concept is missing required 'id' field.")
    if render_mode not in valid_render_modes:
        add("invalid_render_mode", "FAIL", "schema", f"render_mode must be one of {sorted(valid_render_modes)}.", render_mode or "(empty)")
    if visual_style not in valid_visual_styles:
        add("invalid_visual_style", "FAIL", "schema", f"visual_style must be one of {sorted(valid_visual_styles)}.", visual_style or "(empty)")
    if archetype not in valid_archetypes:
        add("invalid_ad_archetype", "FAIL", "schema", f"ad_archetype must be one of {sorted(valid_archetypes)}.", archetype or "(empty)")
    if lane not in {"evergreen", "bundle", "bof_flash_sale"}:
        add("invalid_lane", "FAIL", "schema", "lane must be one of ['bof_flash_sale', 'bundle', 'evergreen'].", lane or "(empty)")

    if case:
        exp_lane = str(case.get("expected_lane") or "").strip()
        if exp_lane and lane != exp_lane:
            add("lane_mismatch", "FAIL", "offer_grounding", f"Requested campaign lane is '{exp_lane}', got '{lane or '(empty)'}'.", lane)
        exp_arch = str(case.get("expected_archetype") or "").strip()
        if exp_arch and archetype != exp_arch:
            add("archetype_mismatch", "FAIL", "schema", f"Requested ad_archetype is '{exp_arch}', got '{archetype or '(empty)'}'.", archetype)
        exp_rm = str(case.get("expected_render_mode") or "").strip()
        if exp_rm and render_mode != exp_rm:
            add("render_mode_mismatch", "FAIL", "schema", f"Requested render_mode is '{exp_rm}', got '{render_mode or '(empty)'}'.", render_mode)

    # 2. On-image copy & Meta copy punctuation + brand hard bans
    copy_lines = collect_layout_copy_lines(concept)
    canvas_text = "\n".join(text for _, text in copy_lines)
    ad_word_count = count_words(canvas_text)

    if not copy_lines:
        add("empty_copy_zones", "FAIL", "schema", "Concept has no on-image copy in layout_zones.")

    meta_copy = concept.get("meta_ad_copy") if isinstance(concept.get("meta_ad_copy"), dict) else {}
    meta_primary = str(meta_copy.get("primary_text") or "").strip()
    meta_headline = str(meta_copy.get("headline") or "").strip()
    meta_cta = str(meta_copy.get("cta_button") or "").strip()
    if not meta_primary or not meta_headline:
        add("missing_meta_ad_copy", "FAIL", "schema", "meta_ad_copy must include non-empty primary_text and headline.")
    meta_text = f"{meta_primary}\n{meta_headline}\n{meta_cta}".strip()

    campaign_offer = str(concept.get("campaign_offer") or "").strip()
    promo_code = str(concept.get("promo_code") or "").strip()
    full_copy_text = "\n".join(x for x in (canvas_text, meta_text, campaign_offer) if x)

    # Universal punctuation & cliche bans (canvas + meta)
    for rule in universal.get("hard_punctuation_bans") or []:
        pat = rule["pattern"]
        hit_canvas = next((f"{k}: {v}" for k, v in copy_lines if re.search(pat, v, flags=re.IGNORECASE)), None)
        if hit_canvas:
            add(rule["code"], rule["severity"], "punctuation", rule["message"], hit_canvas)
        elif meta_text and re.search(pat, meta_text, flags=re.IGNORECASE):
            add(f"meta_{rule['code']}", rule["severity"], "punctuation", f"Meta copy violation: {rule['message']}", meta_text[:90])

    # Brand hard bans (canvas + meta + campaign_offer, or CTA-scoped for raw CTA price rules)
    cta_canvas_lines = [text for zid, text in copy_lines if any(k in zid.lower() for k in ("cta", "button", "pill"))]
    cta_canvas_text = "\n".join(cta_canvas_lines)
    for rule in brand_spec.get("hard_bans") or []:
        pat = rule["pattern"]
        if rule.get("scope") == "cta":
            canvas_pat = rule.get("canvas_pattern") or pat
            m_cta = re.search(pat, cta_canvas_text, flags=re.IGNORECASE) if cta_canvas_text else None
            m_canvas = re.search(canvas_pat, canvas_text, flags=re.IGNORECASE) if canvas_text else None
            m_meta_cta = re.search(pat, meta_cta, flags=re.IGNORECASE) if meta_cta else None
            if m_cta:
                add(rule["code"], rule["severity"], "brand_hard_ban", rule["message"], m_cta.group(0))
            elif m_canvas:
                add(rule["code"], rule["severity"], "brand_hard_ban", rule["message"], m_canvas.group(0))
            elif m_meta_cta:
                add(f"meta_{rule['code']}", rule["severity"], "brand_hard_ban", f"Meta CTA violation: {rule['message']}", m_meta_cta.group(0))
            continue
        m_canvas = re.search(pat, canvas_text, flags=re.IGNORECASE)
        m_meta = re.search(pat, meta_text, flags=re.IGNORECASE)
        m_offer = re.search(pat, campaign_offer, flags=re.IGNORECASE)
        if m_canvas:
            add(rule["code"], rule["severity"], "brand_hard_ban", rule["message"], m_canvas.group(0))
        elif m_meta:
            add(f"meta_{rule['code']}", rule["severity"], "brand_hard_ban", f"Meta copy violation: {rule['message']}", m_meta.group(0))
        elif m_offer:
            add(f"offer_{rule['code']}", rule["severity"], "brand_hard_ban", f"Offer field violation: {rule['message']}", m_offer.group(0))

    # Stim-free single-SKU guard: if brief features ONLY krag_liquid_bottle (CARN-3000), ban caffeine/stimulant claims anywhere in copy
    craft_locks_preview = concept.get("craft_locks") if isinstance(concept.get("craft_locks"), dict) else {}
    shown_preview = [str(s).strip() for s in (craft_locks_preview.get("skus_shown") or []) if str(s).strip()]
    req_skus_preview = [str(s).strip() for s in ((case or {}).get("required_skus") or []) if str(s).strip()]
    if brand_spec.get("brand_id") == "krag-nutrition" and (shown_preview == ["krag_liquid_bottle"] or req_skus_preview == ["krag_liquid_bottle"]):
        stim_re = re.compile(
            r"(?<!no )(?<!zero )(?<!0 )(?<!0mg )(?<!0 mg )(?<!without )(?<!free of )\b(?:caffeine(?!-free)(?!\s+free)|stimulant\s+kick|200\s*mg\s+caffeine)\b",
            flags=re.IGNORECASE,
        )
        if not any(a["code"] in {"wrong_carnitine_caffeine", "meta_wrong_carnitine_caffeine"} for a in assertions):
            m_stim_c = stim_re.search(canvas_text)
            m_stim_m = stim_re.search(meta_text)
            if m_stim_c:
                add("wrong_carnitine_caffeine", "FAIL", "brand_hard_ban", "KRAG CARN-3000 is 100% STIM-FREE and contains zero caffeine.", m_stim_c.group(0))
            elif m_stim_m:
                add("meta_wrong_carnitine_caffeine", "FAIL", "brand_hard_ban", "Meta copy violation: KRAG CARN-3000 is 100% STIM-FREE and contains zero caffeine.", m_stim_m.group(0))

    # 3. Canonical offer & promo code grounding
    if case:
        req_code = str(case.get("required_promo_code") or "").strip()
        if req_code:
            if req_code.lower() not in f"{promo_code} {full_copy_text}".lower():
                add("missing_required_promo_code", "FAIL", "offer_grounding", f"BOF flash sale must include canonical promo code '{req_code}'.", promo_code or "(missing)")
        for tok in case.get("required_offer_tokens") or []:
            tok_norm = re.sub(r"\s+", " ", str(tok).strip().lower())
            hay_norm = re.sub(r"\s+", " ", full_copy_text.lower())
            if not tok_norm:
                continue
            matched = tok_norm in hay_norm
            if not matched:
                # Allow minor formatting equivalence like "30 day" vs "30-day"
                alt = tok_norm.replace("-", " ")
                matched = alt in hay_norm.replace("-", " ")
            if not matched:
                # Allow up to 3 descriptive adjectives between quantity and noun (e.g. "31 full-strength daily servings" for "31 servings")
                tok_words = tok_norm.split()
                if len(tok_words) == 2 and re.match(r"^\d+", tok_words[0]):
                    flex_pat = rf"\b{re.escape(tok_words[0])}(?:\s+[a-z0-9-]+){{0,3}}\s+{re.escape(tok_words[1])}\b"
                    matched = bool(re.search(flex_pat, hay_norm, flags=re.IGNORECASE))
            if not matched:
                add("missing_required_offer_token", "FAIL", "offer_grounding", f"Brief must ground canonical fact/offer token '{tok}'.", tok)

    # 4. Copy budget, bullet diet, and redundancy checks
    word_cap = int(word_caps.get(archetype, 35))
    if ad_word_count > word_cap:
        add("brief_copy_over_budget", "WARN", "copy_economy", f"Canvas copy has {ad_word_count} words (max {word_cap} for {archetype or 'standard'}). Trim copy.", f"{ad_word_count} > {word_cap}")

    zones = concept.get("layout_zones") if isinstance(concept.get("layout_zones"), list) else []
    headline_txt = ""
    subhead_txt = ""
    bullets: list[str] = []
    for z in zones:
        if not isinstance(z, dict):
            continue
        zid = str(z.get("zone_id") or "").lower()
        txt = z.get("text")
        if zid.startswith("headline"):
            headline_txt += " " + (" ".join(str(x) for x in txt) if isinstance(txt, list) else str(txt or ""))
        elif zid == "subhead" and isinstance(txt, str):
            subhead_txt = txt.strip()
        elif "bullet" in zid or "reason" in zid:
            if isinstance(txt, list):
                for x in txt:
                    s = str(x).strip()
                    if s:
                        bullets.extend(split_bullet_string(s) if ("\n" in s or "•" in s) else [re.sub(r"^\s*(?:[-*•▪▸·]+|\d+[.)])\s+", "", s).strip()])
            elif isinstance(txt, str) and txt.strip():
                bullets.extend(split_bullet_string(txt))

    if archetype in {"product_card", "split_comparison"} and len(bullets) > 3:
        add("too_many_bullets", "WARN", "copy_economy", f"Found {len(bullets)} bullets on {archetype}. Limit to 3 bullets max.", f"{len(bullets)} bullets")
    if archetype == "product_card":
        long_b = [b for b in bullets if count_words(b) > 7]
        if long_b:
            add("long_bullet_line", "WARN", "copy_economy", "Product-card bullets must stay 7 words max per line.", long_b[0])

    brand_ignore = set(re.findall(r"[a-z0-9]+", str(brand_spec.get("brand_name") or "").lower()))
    if subhead_txt and bullets:
        sub_toks = meaningful_tokens(subhead_txt, extra_ignore=brand_ignore)
        for b in bullets:
            overlap = sub_toks & meaningful_tokens(b, extra_ignore=brand_ignore)
            if len(overlap) >= 2:
                add("copy_double_time_redundancy", "WARN", "copy_economy", "Subhead and bullet repeat the same detail. Keep each fact in one spot.", f"{sorted(overlap)}: '{subhead_txt}' vs '{b}'")
                break

    if headline_txt.strip() and subhead_txt:
        h_days = set(re.findall(r"\b(\d+)\s*-?\s*days?\b", headline_txt, flags=re.IGNORECASE))
        s_days = set(re.findall(r"\b(\d+)\s*-?\s*days?\b", subhead_txt, flags=re.IGNORECASE))
        dup = h_days & s_days
        if dup:
            add("headline_subhead_duplication", "WARN", "copy_economy", "Headline and subhead duplicate the same guarantee day count. Keep guarantee in one zone.", f"{sorted(dup)}-day")

    # 5. SKU binding & reference hygiene
    craft_locks = concept.get("craft_locks") if isinstance(concept.get("craft_locks"), dict) else {}
    skus_shown = [str(s).strip() for s in (craft_locks.get("skus_shown") or []) if str(s).strip()]
    brand_skus = brand_spec.get("skus") or {}

    for sid in skus_shown:
        if sid not in brand_skus:
            add("unknown_sku_id", "FAIL", "sku_and_refs", f"SKU '{sid}' is not in {brand_spec.get('brand_id')} catalog. Valid: {sorted(brand_skus.keys())}.", sid)

    if case is not None and "required_skus" in case:
        req_skus = [str(s).strip() for s in (case.get("required_skus") or []) if str(s).strip()]
        if not req_skus:
            if skus_shown:
                add("unexpected_skus_on_zero_product", "FAIL", "sku_and_refs", "zero_product concept must keep craft_locks.skus_shown empty ([]).", str(skus_shown))
        else:
            if set(skus_shown) != set(req_skus):
                add("sku_selection_mismatch", "FAIL", "sku_and_refs", f"Expected skus_shown={sorted(req_skus)}, got {sorted(skus_shown)}.", str(skus_shown))

    refs = concept.get("references")
    available_refs = set(case.get("available_refs") or []) if case else None
    if not isinstance(refs, list):
        add("invalid_references_field", "FAIL", "sku_and_refs", "references must be a list of {path, role, note} objects.")
        refs = []

    role_counts: Counter = Counter()
    product_refs: list[str] = []
    for idx, ref in enumerate(refs, start=1):
        if not isinstance(ref, dict):
            add("invalid_reference_entry", "FAIL", "sku_and_refs", "Each reference must be an object with 'path' and 'role'.", f"references[{idx}]")
            continue
        role = str(ref.get("role") or "").strip()
        raw_p = str(ref.get("path") or "").strip()
        if role not in valid_ref_roles:
            add("invalid_reference_role", "FAIL", "sku_and_refs", f"Reference role must be one of {sorted(valid_ref_roles)}.", role or "(empty)")
            continue
        role_counts[role] += 1
        if not raw_p:
            add("missing_reference_path", "FAIL", "sku_and_refs", "Reference entry is missing 'path'.", f"references[{idx}]")
        elif available_refs is not None and raw_p not in available_refs:
            add("missing_reference_file", "FAIL", "sku_and_refs", f"Reference path '{raw_p}' is not in available_refs ({sorted(available_refs)}).", raw_p)
        if role in {"real_texture_photo", "studio_text_truth", "base_photo"} and raw_p:
            product_refs.append(raw_p)

    if role_counts["layout_swipe"] > 1:
        add("multiple_layout_swipes", "FAIL", "sku_and_refs", "Use at most 1 layout_swipe per concept so templates do not fight.", f"{role_counts['layout_swipe']} swipes")
    if role_counts["brand_logo"] > 1:
        add("multiple_brand_logos", "FAIL", "sku_and_refs", "Use at most 1 brand_logo reference per concept.", f"{role_counts['brand_logo']} logos")
    if len(refs) > 5:
        add("too_many_ai_reference_images", "FAIL", "sku_and_refs", f"Concept sends {len(refs)} reference images (cap is 5).", str(len(refs)))
    if render_mode == "photo_plus_code" and not product_refs:
        add("missing_base_photo", "FAIL", "sku_and_refs", "photo_plus_code requires at least 1 base_photo or real photo reference.")
    if archetype == "zero_product" and (role_counts["studio_text_truth"] + role_counts["real_texture_photo"]) > 0:
        add("zero_product_has_product_ref", "WARN", "sku_and_refs", "zero_product archetype must not attach product studio/texture photos.", ", ".join(product_refs))

    # Wrong SKU photo guard
    if skus_shown and brand_skus:
        other_photos = {
            Path(info["verified_photo_path"]).name: sid
            for sid, info in brand_skus.items()
            if sid not in skus_shown and info.get("verified_photo_path")
        }
        for ref in refs:
            if isinstance(ref, dict) and ref.get("role") == "studio_text_truth" and ref.get("path"):
                fname = Path(str(ref["path"])).name
                if fname in other_photos:
                    add("wrong_sku_photo_attached", "FAIL", "sku_and_refs", f"Photo '{fname}' belongs to SKU '{other_photos[fname]}', which is not in skus_shown ({skus_shown}).", str(ref["path"]))

    # 6. Variants & 9:16 safe-zone lock
    variants = concept.get("variants") if isinstance(concept.get("variants"), list) else []
    if not variants:
        add("missing_variants", "FAIL", "placements", "Concept must declare at least one entry in variants.")
    seen_vids: set[str] = set()
    declared_ars: set[str] = set()
    for v in variants:
        if not isinstance(v, dict):
            continue
        vid = str(v.get("variant_id") or "").strip()
        if not vid:
            add("missing_variant_id", "FAIL", "placements", "Variant is missing variant_id.")
        elif vid in seen_vids:
            add("duplicate_variant_id", "FAIL", "placements", "Duplicate variant_id in variants.", vid)
        seen_vids.add(vid)
        ar = str(v.get("aspect_ratio") or "").strip()
        if ar not in valid_ars:
            add("invalid_variant_aspect_ratio", "FAIL", "placements", f"aspect_ratio must be one of {sorted(valid_ars)}.", ar or "(empty)")
        else:
            declared_ars.add(ar)
        if ar == "9:16":
            szn = str(v.get("safe_zone_note") or craft_locks.get("safe_zone_note") or "").strip()
            if not szn or not ("16" in szn or "18" in szn or "safe" in szn.lower() or "clear" in szn.lower()):
                add("missing_9x16_safe_zone_note", "WARN", "placements", "9:16 variant must include an explicit safe_zone_note (keep top 16% and bottom 18% clear).", vid or "9:16")

    if case:
        for req_ar in case.get("expected_aspect_ratios") or []:
            if req_ar not in declared_ars:
                add("missing_required_aspect_ratio", "FAIL", "placements", f"Requested placement aspect_ratio '{req_ar}' missing from variants.", str(sorted(declared_ars)))

    # 7. Brand world, category room fit, and affirmative scene prompt hygiene
    scene = concept.get("scene") if isinstance(concept.get("scene"), dict) else {}
    scene_parts: list[str] = []
    for k in ("environment", "lighting", "camera", "open_text_zone"):
        val = scene.get(k)
        if isinstance(val, str) and val.strip():
            scene_parts.append(val.strip())
    for prop in (scene.get("props") or []):
        if isinstance(prop, str) and prop.strip():
            scene_parts.append(prop.strip())
    if isinstance(craft_locks.get("canvas_background"), str) and craft_locks["canvas_background"].strip():
        scene_parts.append(craft_locks["canvas_background"].strip())
    scene_blob = " | ".join(scene_parts)

    if not scene_blob:
        add("empty_scene", "FAIL", "scene_and_world", "scene description is empty.")

    # Brand-world bleed soft flags checked across both copy and scene
    for rule in brand_spec.get("soft_flags") or []:
        m = re.search(rule["pattern"], f"{scene_blob}\n{canvas_text}", flags=re.IGNORECASE)
        if m:
            add(rule["code"], rule["severity"], "scene_and_world", rule["message"], m.group(0))

    # Affirmative scene phrasing check
    for pat in universal.get("negative_scene_patterns") or []:
        m = re.search(pat, scene_blob, flags=re.IGNORECASE)
        if m:
            add("scene_negative_phrasing", "WARN", "scene_and_world", "Scene description uses negative phrasing. Describe only what should appear positively.", m.group(0))
            break

    # Studio vs raw phone lens mismatch check
    if visual_style == "studio":
        for pat in universal.get("raw_phone_only_patterns") or []:
            m = re.search(pat, scene_blob, flags=re.IGNORECASE)
            if m:
                add("style_camera_mismatch", "WARN", "scene_and_world", "Raw phone lens/camera cue used inside a 'studio' ad. Keep phone lens cues on raw_phone_ugc only.", m.group(0))
                break

    # Category-aware room usage check: bathroom sink is invalid for drinks/supplements, valid for skincare
    category = str(brand_spec.get("category") or "").strip().lower()
    if category != "clean_skincare":
        m_bath = BATHROOM_SINK_RE.search(scene_blob)
        if m_bath:
            add("room_usage_mismatch", "WARN", "scene_and_world", "Bathroom sink/vanity detected for an ingestible supplement. Stage drinks/capsules on a kitchen counter, breakfast table, gym bench, or clean studio surface.", m_bath.group(0))

    fail_count = sum(1 for a in assertions if a["severity"] == "FAIL")
    warn_count = sum(1 for a in assertions if a["severity"] == "WARN")
    strict_pass = (fail_count == 0 and warn_count == 0)
    hard_pass = (fail_count == 0)
    verdict = "PASS" if strict_pass else ("WARN" if hard_pass else "FAIL")

    return {
        "case_id": str((case or {}).get("case_id") or concept.get("id") or ""),
        "brand_id": str(brand_spec.get("brand_id") or ""),
        "verdict": verdict,
        "strict_pass": strict_pass,
        "hard_pass": hard_pass,
        "fail_count": fail_count,
        "warn_count": warn_count,
        "ad_copy_words": ad_word_count,
        "assertions": assertions,
    }


def format_feedback_for_repair(result: dict[str, Any]) -> str:
    """Format deterministic assertion failures cleanly for a Layer-3 repair turn."""
    if result.get("strict_pass"):
        return "ALL CHECKS PASSED."
    lines = [
        f"Deterministic preflight returned {result['verdict']} ({result['fail_count']} FAIL, {result['warn_count']} WARN). Fix EVERY issue below and return ONLY the corrected JSON object:"
    ]
    for i, a in enumerate(result.get("assertions") or [], start=1):
        ev = f" | evidence: {a['evidence']}" if a.get("evidence") else ""
        lines.append(f"{i}. [{a['severity']}] {a['code']}: {a['message']}{ev}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a CPG static ad brief JSON deterministically.")
    parser.add_argument("brief_json", type=Path, help="Path to brief JSON file")
    parser.add_argument("--brand", required=True, help="Brand ID (e.g., cairn-mineral, krag-nutrition, fen-and-oat)")
    parser.add_argument("--specs-dir", type=Path, default=Path(__file__).resolve().parent / "specs", help="Directory containing universal.json and <brand>.json")
    args = parser.parse_args()

    universal = load_json(args.specs_dir / "universal.json")
    brand_spec = load_json(args.specs_dir / f"{args.brand}.json")
    raw = args.brief_json.read_text(encoding="utf-8")
    obj, err = extract_json_object(raw)
    if err or obj is None:
        print(json.dumps({"verdict": "FAIL", "strict_pass": False, "error": err}, indent=2))
        return 1

    res = evaluate_brief(obj, universal, brand_spec)
    print(json.dumps(res, indent=2))
    return 0 if res["strict_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
