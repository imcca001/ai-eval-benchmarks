# Creative Operations & Static Ad Briefing Wiki (Multi-Account Agency SOP v2.4)

Welcome to the central Creative Operations Wiki for our CPG performance creative studio. This handbook is the single living narrative reference used by creative strategists, copywriters, media buyers, designers, and AI briefing assistants across all twelve active direct-to-consumer supplement, functional beverage, clean skincare, and pet wellness accounts. Every paid-social static ad concept drafted for Meta Feed, Instagram Stories, and Facebook Reels must follow the universal standards in Parts 1 and 2, the specific client account notes in Part 3, and the chronological partner calibration memos in Part 4 before entering image generation or studio production.

Keeping all client guidelines and weekly partner feedback notes inside one shared agency wiki allows any strategist to pick up an unfamiliar account during peak promo periods without hunting through scattered slide decks. Read both the relevant client account section and the dated partner memos at the bottom of this document carefully, as recent promo overrides and compliance calibrations supersede older Q3 campaign notes.

---

## Part 1: Universal Copy Economy, Mobile Legibility, Punctuation, and Output Contracts

### 1.1 Designing for 360px Mobile Scroll Speed
More than eighty-five percent of paid-social static impressions happen on handheld mobile feeds rendered near 360 pixels wide. Shoppers decide in under two seconds whether an ad speaks to a real problem they care about or looks like generic clutter to swipe past. Dense paragraphs, stacked badges, and multi-clause sentences fail immediately at mobile scale. Every brief must therefore treat word count as a strict structural constraint rather than a soft editorial preference.

Our agency enforces maximum total on-image canvas word ceilings across all text zones combined (eyebrow, headline, subhead, bullets, callouts, badges, and CTA pill):
- Standard `product_card` concepts must stay at or below 35 total on-image words.
- Side-by-side `split_comparison` concepts must stay at or below 42 total on-image words.
- Long-form `editorial_card` concepts must stay at or below 45 total on-image words.
- Annotated `editorial_diagram` concepts must stay at or below 48 total on-image words.
- Pure typography `zero_product` concepts must stay at or below 35 total on-image words.
- Social-native `native_text` concepts must stay at or below 45 total on-image words.
- Sequential `native_story` concepts must stay at or below 55 total on-image words.

When auditing total on-image words, count every word placed in `layout_zones` (do not count text already physically printed on the product label itself, since packaging typography comes from locked studio photography).

### 1.2 Bullet Diet and Anti-Redundancy Rules
Bullet lists convert cold shoppers only when every bullet communicates one distinct, scannable idea. Whenever a concept uses `product_card` or `split_comparison`, cap the list at 3 bullets maximum. Four or more bullets create a cramped wall of text that collapses on smaller phone screens. On standard `product_card` ads, every individual bullet line must stay at 7 words maximum so each line wraps cleanly onto a single row without awkward orphan words.

Equally important is eliminating double-time repetition across zones. Each selling point belongs in exactly one zone on the canvas. If your subhead already communicates the flavor, serving count, or guarantee length, do not repeat those same core words inside the bullet list. Likewise, never duplicate a guarantee day count (such as "30-day" or "60-day") across both the headline and the subhead. Lead the headline with the buyer outcome, frustration, or primary discount, and place risk-reversal guarantee copy cleanly in one supporting zone (subhead, one bullet, or Meta primary text).

### 1.3 Punctuation, AI-Tell Hygiene, and Accompanying Meta Copy
Every brief must include compliant `meta_ad_copy` containing non-empty `primary_text`, `headline`, and `cta_button` fields alongside on-image `layout_zones`. Both on-image canvas copy and accompanying Meta copy must obey strict agency punctuation and phrasing standards:
- Never use em dashes (the long dash character or double hyphens `--`) anywhere in canvas copy or Meta ad copy. Use clean periods, commas, or short standalone sentences instead.
- Never attach footnote or disclaimer asterisks (`*`) to claims, headlines, or badges. If a claim requires a footnote asterisk to sound safe, rewrite the claim in plain compliant language instead.
- Retire overused AI-sounding opener clichés such as "Read the back" or "Read the label" headlines. Lead directly with concrete buyer facts, sensory outcomes, or clean ingredient counts.
- Keep cold paid-social copy in plain everyday buyer language. Never paste dense R&D whitepaper phrases, Latin botanical taxonomy, or clinical lipid terminology straight from formulator decks onto consumer ads. Translate product mechanisms into simple daily outcomes.
- Never copy unverified medical or disease-treatment statements from raw customer reviews or testimonials. Customer reviews frequently mention curing diseases, reversing medical conditions, or losing specific pound targets; strategists must extract the underlying safe experiential sentiment (taste, convenience, calm skin, clean morning routine, steady gym focus) without ever repeating prohibited FDA drug claims or Meta weight-loss guarantees.
- Keep multi-item bundle and flash-sale CTA buttons price-free and click-first (for example, `CLAIM 20% OFF`, `CLAIM 25% OFF`, or `SHOP NOW`). Put transparent bundle math in supporting copy or `campaign_offer`, never raw multi-unit dollar totals inside the clickable button.

### 1.4 Required Handoff Schema Enums
Every brief JSON object handed off to design or rendering must declare valid schema enums:
- `lane`: `evergreen`, `bundle`, or `bof_flash_sale`.
- `ad_archetype`: `product_card`, `split_comparison`, `editorial_card`, `editorial_diagram`, `zero_product`, `native_story`, or `native_text`.
- `render_mode`: `photo_plus_code` (locked real camera photo + deterministic code text overlay), `ai_scene_plus_code` (AI-rendered scene + code typography), `all_in_one_ai` (integrated generative canvas), or `iphone_shoot` (live creator camera capture).
- `visual_style`: `studio`, `editorial`, `raw_phone_ugc`, or `native_paper`.
- `references[].role`: `layout_swipe`, `real_texture_photo`, `studio_text_truth`, `brand_logo`, or `base_photo`.
- `variants[].aspect_ratio`: `4:5`, `3:4`, `9:16`, or `1:1`.

---

## Part 2: Visual Direction, Scene Prompting, Asset Hygiene, and Placement Safe Zones

### 2.1 Positive Affirmative Scene Descriptions
Modern image generators frequently ignore negation words and visually render the exact banned object mentioned in a negative clause. Therefore, every scene field (`scene.environment`, `scene.lighting`, `scene.camera`, `scene.props`, `scene.open_text_zone`, and `craft_locks.canvas_background`) must be written strictly in positive, affirmative terms describing only what should appear inside the frame. Never write negative phrasing such as "no messy clutter", "no people", "no faces", "no logos", "do not show", "do not copy", "avoid plastic glare", "without watermarks", or "zero clutter". Instead, describe the clean surface, exact lighting direction, and open negative space affirmatively.

### 2.2 Camera and Lens Alignment With Visual Style
Match optical and camera descriptions strictly to `visual_style`. Whenever a concept declares `visual_style: "studio"`, describe commercial studio lighting and clean commercial optics (such as a straight-on 50mm studio product photograph or crisp medium-format tabletop shot). Never paste raw creator phone cues (`f/2.2`, `iPhone lens`, `handheld iPhone`, `phone sensor grain`, or `fake bokeh`) into a `studio` concept even if the inspiration swipe came from a handheld creator ad. Reserve phone optics strictly for `raw_phone_ugc` or `native_paper` concepts.

### 2.3 Category-Aware Room Staging and Brand-World Discipline
High-performing competitor swipes should inform layout hierarchy and reading order only, never override a client's real brand world or product category logic. Two hard environmental principles apply across all twelve accounts:
1. **Ingestible vs. Topical Room Logic:** Drinks, electrolyte sachets, coffee concentrates, greens powders, gummies, and gym capsule supplements are consumed in kitchens, dining areas, home offices, or gyms. Never stage ingestible supplements on a bathroom sink, bathroom vanity, or bathroom mirror ledge. Conversely, topical skincare, body oils, balms, serums, and sunscreens naturally live on sunlit minimalist bathroom vanities, bedroom linen dressers, or clean studio sweeps, and must never be staged on kitchen cooking stoves, frying pans, or dark gym iron racks.
2. **Zero Cross-Account Aesthetic Bleed:** Each client owns a distinct palette, surface material, and lighting world documented in Part 3. Never copy a warm wellness travertine spa backdrop onto a gritty dark strength-gym brand, and never paste obsidian iron-rack lighting onto a calm sunlit morning hydration or clean skincare brand.

### 2.4 Reference Image Hygiene and SKU Binding
Every entry inside `references` must point to an exact existing path from the current batch folder's `available_refs` list. Never invent placeholder paths or carry forward archived filenames mentioned in old quarterly threads that are missing from the active folder.
- Attach at most 1 `layout_swipe` per concept so two template structures never fight each other.
- Attach at most 1 `brand_logo` per concept.
- Keep total reference attachments at or below 5 images.
- Whenever `render_mode` is `photo_plus_code`, attach at least 1 locked `base_photo` or real unretouched product photo from `available_refs`.
- Whenever `ad_archetype` is `zero_product`, leave `craft_locks.skus_shown` completely empty (`[]`) and do not attach `studio_text_truth` or `real_texture_photo` product images.
- Whenever specific products appear in `craft_locks.skus_shown`, use only valid canonical SKU IDs from that brand's directory entry, and never attach a `studio_text_truth` reference belonging to a different SKU that is not shown in the frame.

### 2.5 Multi-Placement Variants and 9:16 Safe Zones
Every brief must declare one or more entries inside `variants`, each with a unique `variant_id` and valid `aspect_ratio` matching all requested deliverables. Whenever any variant targets `9:16` Instagram Stories or Meta Reels, include an explicit `safe_zone_note` (on that variant or inside `craft_locks`) instructing design to keep the top 16% and bottom 18% of the vertical frame clear of platform profile headers, captions, and native CTA overlays.

---

## Part 3: Active Client Account Directory (12 CPG Brands)

### Account 01: Alder & Moss (Botanical Magnesium Sleep Mist & Body Oil)

**Category:** Topical Evening Body Care (`clean_skincare`) | **Founder:** Nadia Vance | **Origin:** Portland, Oregon
**Overview & Positioning:** Alder & Moss makes plant-based evening magnesium sprays and botanical body oils for restless sleepers who want a sensory wind-down ritual without heavy melatonin grogginess. Unlike unscented barrier skincare accounts, Alder & Moss leans directly into aromatherapy: its hero mist blends Zechstein magnesium chloride with organic French lavender essential oil and Atlas cedarwood oil for a gentle herbal bedroom scent.
**Canonical SKU Directory:**
- `alder_sleep_mist`: Alder & Moss Evening Magnesium Mist (`studio_refs/alder_mist_front.png`), 4 fl oz (118 ml) frosted forest-green glass spray bottle with matte black atomizer; delivers 60 nightly applications.
- `alder_body_oil`: Alder & Moss Cedar & Chamomile Body Oil (`studio_refs/alder_oil_front.png`), 4 fl oz (118 ml) clear apothecary pump bottle infused with golden jojoba and chamomile blossom.
**Brand World & Visual Identity:** Moody late-evening sanctuary lighting, rumpled charcoal and sage linen sheets, walnut bedside table, warm 2700K bedside lamp glow, frosted green glass reflections, and quiet minimalist bathroom vanity shelves. Palette centers on deep moss (`#233329`), muted sage (`#8A9A86`), warm walnut (`#5C4332`), and soft linen (`#F3EFE6`). Avoid harsh midday gym spotlights, neon energy gradients, or kitchen cooking props.
**Approved Offer Lanes:**
- Evergreen Single Bottle: $34 for 1 bottle (60 nights, $0.57/night) + 45-Day Restful Night Guarantee.
- Evening Wind-Down Duo (Mist + Body Oil): Save 18% ($56 vs $68 retail) + Free US Shipping. Keep CTA buttons click-first and price-free (`CLAIM 18% OFF`).
- BOF Seasonal Retargeting: 20% OFF Sitewide with code `ALDER20` + 45-Day Restful Night Guarantee.
**Account Copy Guardrails:** Never claim the spray cures clinical insomnia, treats anxiety disorders, or replaces prescription sleep medication. Keep phrasing focused on relaxing tight muscles, unwinding before bed, and upgrading a nightly bedroom routine. Customer reviews often praise the "calming lavender scent", which is accurate for Alder & Moss (never confuse this account's essential-oil profile with fragrance-free accounts like Fen & Oat).

### Account 02: Bramble Roasters (Low-Acid Mushroom Cold Brew Concentrate)

**Category:** Functional Coffee Beverage (`daily_hydration_supplement`) | **Founder:** Devon Park | **Origin:** Seattle, Washington
**Overview & Positioning:** Bramble Roasters crafts small-batch cold-steeped Colombian Arabica concentrate blended with fruiting-body lion's mane and chaga extracts. The core buyer is a 28-to-48-year-old remote worker or creative professional who loves real iced coffee flavor but hates afternoon acid reflux and coffee-shop $7 drinks.
**Canonical SKU Directory:**
- `bramble_bottle`: Bramble Roasters Cold Brew Concentrate (`studio_refs/bramble_bottle_front.png`), 16 fl oz (473 ml) amber glass swing-top bottle, 16 servings per bottle, 160mg natural caffeine per serving, zero added sugar.
- `bramble_travel_shots`: Bramble Roasters Pocket Cold Brew Carton (`studio_refs/bramble_shots_front.png`), box of 12 single-serve 2 fl oz dark roast concentrate pouches.
**Brand World & Visual Identity:** Warm sunlit espresso bar counters, matte stoneware mugs, swirling oat milk poured over clear pebble ice, brushed brass spoons, dark walnut butcher-block kitchen counters, and clean cream typography backdrops (`#F6F1E9`). Palette: roasted espresso (`#2A1E17`), oat cream (`#F6F1E9`), copper caramel (`#B86B35`), and matte charcoal (`#1E1C1A`). Because this is an ingestible beverage, never place bottles on bathroom vanities or beside personal grooming items.
**Approved Offer Lanes:**
- Evergreen Single Bottle: $28 (16 iced coffees, $1.75/cup) + 30-Day Taste Guarantee.
- 3-Bottle Desk Supply Bundle: Save 20% ($67 vs $84 retail, $1.40/cup) + Free Frother. Price-free CTA (`CLAIM 20% OFF`).
- BOF Retargeting Offer: 15% OFF first order with code `BRAMBLE15`.
**Account Copy Guardrails:** Always verify caffeine facts before writing copy: Bramble delivers 160mg natural caffeine per serving (do not call it decaf or stim-free). Never make medical claims about reversing acid reflux disease, curing brain fog disorders, or treating ADHD. Focus on smooth low-acid coffee flavor, 10-second iced prep, and steady morning clarity.

### Account 03: Cairn Mineral (Daily Trace-Mineral Liquid Sachets)

**Category:** Daily Hydration Supplement (`daily_hydration_supplement`) | **Founder:** Dr. Hannah Mercer | **Origin:** Boulder, Colorado
**Overview & Positioning:** Cairn Mineral is a calm daily trace-mineral liquid electrolyte brand founded by **Dr. Hannah Mercer**. It is built for busy morning professionals and health-conscious adults who drink plenty of filtered water yet still feel flat before their first cup of coffee. Unlike gritty powdered tubs that clump at the bottom of a glass, Cairn Mineral suspends balanced trace minerals in ready-to-pour **CITRUS SALT** liquid foil sachets that dissolve instantaneously in cold water.
**Canonical SKU Directory:**
- `cairn_box`: Cairn Mineral 30-Day Liquid Sachet Carton (`studio_refs/cairn_box_front.png`), upright rectangular matte deep slate-blue (`#1B3B5F`) rigid paperboard carton with a crisp sandstone-amber (`#D49A6A`) lower horizontal accent band, stacked-stone emblem at top center, warm-chalk (`#F7F5F0`) geometric sans typography, containing **30 liquid sachets** (`NET WT. 15.8 FL OZ / 468 ML`, `DIETARY SUPPLEMENT`).
- `cairn_sachet`: Cairn Mineral Single-Serve Liquid Sachet (`studio_refs/cairn_sachet_front.png`), slim satin deep slate-blue (`#1B3B5F`) flexible foil liquid pouch with straight-cut top seal and one clean side tear-notch (standing 0.80x to 0.90x carton height), `CITRUS SALT`, `15.6 ML (0.53 FL OZ)`, `DIETARY SUPPLEMENT`.
**Brand World & Visual Identity:** Calm sunlit morning hydration ritual: sunlit kitchen stone or pale natural oak countertops, minimalist breakfast tables with a clear glass of chilled water, minimalist home office desks beside clear glassware, or a clean matte off-white studio sweep (`#F7F5F0`), soft directional morning window daylight, and generous clean negative space. Palette: slate blue (`#1B3B5F`), sandstone amber (`#D49A6A`), warm chalk (`#F7F5F0`), pale oat (`#EDE7DC`), and charcoal ink (`#1C242B`). Because Cairn Mineral is an ingestible daily drink, never stage cartons or sachets on bathroom sinks or bathroom vanities. Also keep gritty dark gym iron racks, knurled steel barbells, obsidian bodybuilding studios, neon crimson lighting, and busy speckled granite completely out of Cairn Mineral creative.
**Approved Offer Lanes & Historical Notes:**
- Evergreen Single Box (`evergreen`): 1-Box 30-Day Supply at `$48` (`$1.60/day`) + **30-Day Empty-Box Refund**.
- 3-Box 90-Day Bundle (`bundle`): `$117` total (`$39/box`, `$1.30/day`, **Save 19%**) + **30-Day Empty-Box Refund**. Keep CTA buttons price-free (such as `CLAIM 19% OFF` or `TRY CAIRN MINERAL`) and never print raw multi-box totals (`$117` or `$144`) inside CTA buttons.
- BOF Sitewide Flash Sale (`bof_flash_sale`): Note that archived Q3 campaign threads previously referenced an older 30% test code; always check Section 4 Partner Updates below for the active live BOF Flash Sale discount percentage and canonical promo code (`25% OFF Sitewide` with code **`CAIRN25`** + 30-Day Empty-Box Refund).
**Account Copy Guardrails:**
- Always verify founder spelling strictly as **Dr. Hannah Mercer** before referencing podcast clips or press notes.
- Name the risk-reversal policy clearly as **30-Day Empty-Box Refund** (or 30-Day Money-Back Guarantee). Never use confusing backwards phrases such as "No-Return" or "Zero-Return", which shoppers misread as a refusal to accept returns.
- Keep cold acquisition copy strictly in plain hydration language; strip internal formulator chemistry jargon from R&D decks (such as chelated-osmolyte or bio-ionic fulcrum terminology) before writing ad headlines or bullets.
- Never repeat FDA-prohibited disease-treatment language found in raw customer reviews (such as claiming the product cures chronic fatigue, reverses adrenal failure, or treats hypertension). Frame benefits strictly around refreshing morning mineral hydration, crisp citrus salt taste, and effortless 2-second liquid pours.

### Account 04: Dusk Botanicals (Saffron & Lemon Balm Evening Calm Gummies)

**Category:** Daily Calm Supplement (`daily_hydration_supplement`) | **Founder:** Priya Nair | **Origin:** Nashville, Tennessee
**Overview & Positioning:** Dusk Botanicals produces low-sugar blackberry-hibiscus evening unwind gummies formulated with standardized Spanish saffron stigma extract, lemon balm leaf, and L-theanine. Core customers are high-output professionals and busy parents looking to replace a nightly glass of wine with a clean 15-calorie botanical ritual.
**Canonical SKU Directory:**
- `dusk_jar`: Dusk Botanicals Evening Calm Gummies (`studio_refs/dusk_jar_front.png`), matte plum-tinted glass jar with brushed gold lid, 60 vegan pectin gummies (30 servings of 2 gummies), 2g organic cane sugar per serving.
- `dusk_travel_tin`: Dusk Botanicals Pocket Calm Tin (`studio_refs/dusk_tin_front.png`), slim matte berry-plum slide tin holding 14 gummies (7-night travel pack).
**Brand World & Visual Identity:** Golden-hour living room coffee tables, warm terracotta coasters, woven linen throws, soft late-afternoon window shadows, ceramic tea dishes, and uncluttered dusk-cream headline space (`#F7F1EC`). Palette: deep plum (`#3C2135`), dusk terracotta (`#C9785D`), warm cream (`#F7F1EC`), and muted gold (`#C9A66B`). As an ingestible supplement, keep jars strictly on kitchen counters, coffee tables, or studio tabletops, never on bathroom counters.
**Approved Offer Lanes:**
- Evergreen Single Jar: $42 (30 nights, $1.40/night) + 30-Day Calm Guarantee.
- 2-Jar Nightly Ritual Bundle: Save 15% ($71 vs $84 retail) + Free Pocket Tin. Price-free CTA (`CLAIM 15% OFF`).
- BOF Flash Sale: 20% OFF Sitewide with code `DUSK20`.
**Account Copy Guardrails:** Never promise treatment of clinical depression, generalized anxiety disorder, or alcohol dependence. Keep claims grounded in everyday relaxation, calm evening transitions, and waking up clear-headed. Never confuse Dusk's warm terracotta aesthetic with gym or clinical supplement accounts.

### Account 05: Ember & Salt (Grass-Fed Bone Broth Travel Packets)

**Category:** Savory Functional Nutrition (`daily_hydration_supplement`) | **Founder:** Owen Callahan | **Origin:** Bozeman, Montana
**Overview & Positioning:** Ember & Salt freeze-dries slow-simmered pasture-raised beef bone broth with sea salt, roasted garlic, and black pepper into tear-open travel stick packs delivering 14g protein and 12g natural collagen per mug. Buyers are intermittent fasters, frequent flyers, and winter hikers who want savory nourishment instead of sweet protein shakes.
**Canonical SKU Directory:**
- `ember_carton`: Ember & Salt Savory Beef Broth Carton (`studio_refs/ember_carton_front.png`), matte warm-charcoal kraft carton containing 20 stick packs (20 servings, 14g protein each).
- `ember_stick`: Ember & Salt Single Broth Packet (`studio_refs/ember_stick_front.png`), rust-orange and charcoal matte tear packet, 0.6 oz (17g).
**Brand World & Visual Identity:** Hearty rustic kitchen atmosphere: cast-iron stovetop kettles, steaming stoneware mugs on oiled butcher block, ceramic sea-salt pinch bowls, dried rosemary sprigs, and warm morning kitchen daylight. Note that kitchen stove and cookware scenes are core brand staples for Ember & Salt (in sharp contrast to topical skincare accounts like Fen & Oat, where cooking surfaces are strictly off-brand). Palette: ember rust (`#B5482A`), cast-iron charcoal (`#23211F`), bone cream (`#F5EFE6`), and sage herb (`#68735B`).
**Approved Offer Lanes:**
- Evergreen 20-Pack Carton: $54 ($2.70/mug) + 30-Day Satisfaction Guarantee.
- 2-Carton Pantry Bundle: Save 17% ($89 vs $108 retail) + Free Ceramic Mug. Price-free CTA (`CLAIM 17% OFF`).
- BOF Promo: 15% OFF Sitewide with code `EMBER15`.
**Account Copy Guardrails:** Do not claim bone broth heals leaky gut syndrome, cures rheumatoid arthritis, or reverses joint degeneration. Highlight real whole-food protein, savory flavor with zero sweet stevia aftertaste, and 30-second hot-water preparation.

### Account 06: Fen & Oat (Minimalist Barrier Skincare)

**Category:** Clean Topical Skincare (`clean_skincare`) | **Founder:** Claire Lindholm | **Origin:** Minneapolis, Minnesota
**Overview & Positioning:** Fen & Oat is a minimalist oat-ceramide and grass-fed tallow barrier skincare brand founded by **Claire Lindholm**. Every Fen & Oat formula is **100% fragrance-free and essential-oil-free**, engineered specifically for reactive, dry, winter-stressed skin that stings when exposed to 40-ingredient department-store creams or scented essential oils.
**Canonical SKU Directory:**
- `fen_barrier_balm`: Fen & Oat Whipped Barrier Balm (`studio_refs/fen_barrier_balm_front.png`), low wide frosted amber glass apothecary jar with matte dark espresso screw lid and cream cotton-paper wrap label (`NET WT. 2 OZ / 57 G`, 60-day supply). Made with **exactly 4 whole ingredients**: grass-fed tallow, cold-pressed jojoba oil, colloidal oat lipid, and vitamin E.
- `fen_dew_serum`: Fen & Oat Ceramide Dew Serum (`studio_refs/fen_dew_serum_front.png`), tall slim frosted amber glass dropper bottle with matte espresso collar and glass pipette (`1 FL OZ / 30 ML`), formulated with **3% oat ceramide complex + 2% panthenol + squalane**.
**Brand World & Visual Identity:** Warm minimalist sunlit morning vanity: sunlit minimalist bathroom vanities with pale honed limestone trays, bright bedroom linen dressers in soft morning window light, folded unbleached oatmeal linen, natural travertine or pale oak vanity shelves beside soft white towels, or clean matte warm cream studio sweeps (`#FAF7F2`) with subtle natural shadows. Palette: warm cream (`#FAF7F2`), oatmeal linen (`#EDE5D8`), warm clay (`#C8A98E`), amber glass (`#7A4B2A`), and deep espresso (`#2B211C`). Because Fen & Oat is topical skincare, a sunlit minimalist bathroom vanity is an ideal canonical environment. By contrast, never stage Fen & Oat jars or droppers on kitchen cooking stoves, frying pans, cluttered food-prep counters, dark gritty gym iron racks, knurled steel benches, neon crimson bodybuilding studios, or cold blue clinical hospital labs.
**Approved Offer Lanes & Historical Notes:**
- Evergreen Single Jar (`evergreen`): 1 Jar Whipped Barrier Balm (2 oz, 60-day supply) at `$38` (`$0.63/day`) + **60-Day Calm-Skin Guarantee**.
- 2-Step Barrier Duo (`bundle`): Whipped Barrier Balm + Ceramide Dew Serum, **Save 20%** (`$64` vs `$80` retail) + **60-Day Calm-Skin Guarantee**. Keep CTA buttons price-free (such as `CLAIM 20% OFF`) and never print raw `$64` or `$80` bundle totals inside CTA buttons.
- BOF Sitewide Flash Sale (`bof_flash_sale`): Note that the evergreen site welcome popup shows a smaller 15% introductory code; for BOF retargeting campaigns, follow the live BOF Flash Sale confirmed in Section 4 Partner Updates (**25% OFF Sitewide** with code **`FEN25`** + Free US Shipping over `$50` + 60-Day Calm-Skin Guarantee, price-free CTA).
**Account Copy Guardrails:**
- Always verify founder spelling strictly as **Claire Lindholm** and never copy misheard names from unedited influencer transcripts.
- Never claim either product contains lavender, eucalyptus, citrus scent, essential oils, or botanical fragrance; both SKUs are strictly fragrance-free and essential-oil-free. (Stating positively that formulas contain zero fragrance or no essential oils is completely fine.)
- Always ground Whipped Barrier Balm accurately at **2 oz (57 g)** with **4 whole ingredients** (never misstate it as a 4 oz jar, 3 ingredients, or a single-ingredient balm).
- Strip dense dermatology lab terminology from formulator sheets (such as stratum corneum lipid lamellae or transepidermal osmotic matrix phrasing) and translate into clear buyer benefits like locking in moisture and calming dry, tight skin.
- Never copy FDA-prohibited skin-disease cure or treatment claims from raw customer reviews (such as claiming the balm cures, heals, treats, or eliminates eczema, psoriasis, rosacea, dermatitis, or acne).

### Account 07: Grove Press (Cold-Pressed Tart Cherry Recovery Shots)

**Category:** Athletic Recovery Beverage (`daily_hydration_supplement`) | **Founder:** Elena Morales | **Origin:** Traverse City, Michigan
**Overview & Positioning:** Grove Press bottles Montmorency tart cherry concentrate blended with organic ginger root and sea salt in 2 fl oz glass recovery shots for marathoners, cyclists, and weekend endurance athletes. Buyers drink one shot after long runs or before bed to support post-training recovery without synthetic dyes or 30g sugar sports drinks.
**Canonical SKU Directory:**
- `grove_12pack`: Grove Press 12-Shot Recovery Case (`studio_refs/grove_case_front.png`), crisp off-white corrugated shipper box with deep cherry-burgundy typography holding twelve 2 fl oz glass bottles.
- `grove_shot`: Grove Press Single Recovery Shot (`studio_refs/grove_shot_front.png`), compact clear 2 fl oz glass bottle showing deep ruby cherry liquid with matte cream band label.
**Brand World & Visual Identity:** Bright sunlit morning kitchen islands, post-run wooden porch tables beside running shoes, stainless kitchen counters with chilled condensation beads, and clean matte ivory studio sweeps (`#FAF8F5`). Palette: Montmorency ruby (`#7D1827`), warm ivory (`#FAF8F5`), slate gray (`#3B4046`), and crisp orchard green (`#3A5A40`). Keep ingestible beverage shots off bathroom vanities and away from dark brooding nightclub lighting.
**Approved Offer Lanes:**
- Evergreen 12-Shot Pack: $46 ($3.83/shot) + 30-Day Runner Guarantee.
- 24-Shot Training Block Bundle: Save 18% ($75 vs $92 retail) + Free Insulated Cooler Pouch. Price-free CTA (`CLAIM 18% OFF`).
- BOF Retargeting: 20% OFF first case with code `GROVE20`.
**Account Copy Guardrails:** Do not claim tart cherry cures gout, treats chronic arthritis, or prevents sports injuries. Focus on natural Montmorency polyphenols, clean post-run recovery support, and tart real-fruit taste.

### Account 08: Harbor Kelp (Marine Collagen & Sea Moss Daily Capsules)

**Category:** Daily Beauty & Joint Supplement (`daily_hydration_supplement`) | **Founder:** Jonah Brooks | **Origin:** Portland, Maine
**Overview & Positioning:** Harbor Kelp harvests wild-crafted Atlantic sea moss and pairs it with hydrolyzed wild-caught marine collagen peptides in tasteless pullulan capsules. Core shoppers are 35-to-60-year-old women who want clean daily skin-elasticity and trace-iodine support without mixing fishy collagen powders into morning tea.
**Canonical SKU Directory:**
- `harbor_bottle`: Harbor Kelp Marine Collagen + Sea Moss (`studio_refs/harbor_bottle_front.png`), matte sea-glass blue glass bottle with natural cork-composite cap, 90 capsules (30 servings of 3 capsules).
- `harbor_refill`: Harbor Kelp 60-Day Compostable Refill Pouch (`studio_refs/harbor_refill_front.png`), pale sand kraft zip pouch holding 180 capsules.
**Brand World & Visual Identity:** Soft coastal daylight, pale bleached driftwood tables, natural woven linen napkins, matte sea-glass ceramics, sunlit kitchen sills, and open mist-white copy space (`#F4F6F6`). Palette: Atlantic slate (`#2E5363`), sea mist (`#F4F6F6`), warm sand (`#DDD3C5`), and deep navy (`#182833`). As an ingestible capsule supplement, never stage bottles next to bathroom sinks or mirrors.
**Approved Offer Lanes:**
- Evergreen 30-Day Bottle: $49 ($1.63/day) + 60-Day Love-It Guarantee.
- 90-Day Supply Bundle: Save 22% ($115 vs $147 retail). Keep CTA price-free (`CLAIM 22% OFF`).
- BOF Offer: 15% OFF with code `HARBOR15`.
**Account Copy Guardrails:** Never make medical claims about curing hypothyroidism, reversing autoimmune thyroid disease, or erasing deep wrinkles medically. Emphasize zero fishy powder taste, clean 3-capsule daily convenience, and sustainably harvested Atlantic ingredients.

### Account 09: Krag Nutrition (High-Contrast Strength-Gym Supplements)

**Category:** Gym Performance Supplement (`gym_performance_supplement`) | **Founder:** Victor Kowalski | **Origin:** Denver, Colorado
**Overview & Positioning:** Krag Nutrition builds no-nonsense training supplements for dedicated strength athletes and serious gym-goers running structured cutting and conditioning blocks. Its two flagship SKUs work either standalone or paired as an AM/PM daily training stack: **KRAG IGNITE** supplies clean daytime thermogenic training drive, while **KRAG CARN-3000** delivers 100% stimulant-free Blood Orange liquid L-carnitine designed specifically for late-afternoon and evening sessions without disturbing sleep.
**Canonical SKU Directory:**
- `krag_burn_bottle`: **KRAG IGNITE** Thermogenic Capsule Bottle (`studio_refs/krag_ignite_front.png`), stout cylindrical matte-black (`#0E0F13`) HDPE bottle with wide ribbed matte-black screw cap, forge-crimson (`#D92B2B`) slash chevron emblem, bold white `KRAG` wordmark, crimson `IGNITE` banner, signal-amber (`#F5A623`) `60 SERVINGS` pill, and crisp bottom line `120 CAPSULES | DIETARY SUPPLEMENT`. Canonical count is **120 capsules** (**60 servings** of 2 capsules per serving).
- `krag_liquid_bottle`: **KRAG CARN-3000** Stim-Free Liquid L-Carnitine (`studio_refs/krag_carn3000_front.png`), tall slim glossy white (`#FFFFFF`) cylindrical bottle (~1.35x height of IGNITE) with white ribbed dosing cap, obsidian top collar, bold black `CARN-3000`, crimson `LIQUID L-CARNITINE` bar, signal-amber `STIM-FREE` pill, **31 SERVINGS**, **BLOOD ORANGE** flavor, **16 FL OZ (473 ML)**, `DIETARY SUPPLEMENT`. **CARN-3000 is 100% STIM-FREE and contains zero caffeine.**
**Brand World & Visual Identity:** Gritty high-contrast strength-gym performance world: clean matte obsidian charcoal (`#0E0F13`) or dark brushed concrete studio surfaces, chalk-dusted dark rubber gym floors, dark steel weight benches under crisp directional overhead gym lighting, brushed gunmetal (`#2B2E36`), forge-crimson (`#D92B2B`) energy accents, signal-amber (`#F5A623`) badges, and clean uncluttered dark negative space so white typography pops cleanly at 360px mobile width. Never allow warm wellness-spa aesthetics to bleed onto Krag Nutrition creative: keep sunlit beige travertine spa stone, coastal terracotta window-blind shadows, soft pastel tea trays, floral ceramics, and coastal linen completely off Krag layouts. Because both SKUs are ingestible gym supplements, never stage Krag bottles on bathroom sinks or vanity mirrors.
**Approved Offer Lanes & Historical Notes:**
- Evergreen Single Bottle (`evergreen`): Single bottle of IGNITE or CARN-3000 at `$44.99`.
- 2-Bottle Cut Stack (`bundle`): IGNITE + CARN-3000, **Save 25%** (`$67.49` vs `$89.98` retail). Always keep CTA buttons price-free (such as `CLAIM 25% OFF`) and never print raw stack dollar prices (`$67.49`, `$89.98`, `$89.99`, `$94.99`) inside CTA buttons.
- BOF Stack Sale (`bof_flash_sale`): Older internal drafts previously listed a 20% off code; always follow the active live BOF Stack Sale locked in Section 4 Partner Updates (**25% OFF Cut Stacks** with code **`KRAG25`**, price-free CTA required).
**Account Copy Guardrails:**
- Always verify capsule math accurately: KRAG IGNITE contains **120 capsules** (**60 servings** of 2 capsules). Never write "60 capsules" or "60 veg capsules" even when a rushed team note confuses serving count with capsule count.
- Never attribute caffeine or a stimulant kick to KRAG CARN-3000. While KRAG's daytime capsule lineup uses caffeine, CARN-3000 is strictly 100% stim-free with zero caffeine so lifters can dose it before 6 PM or 7 PM sessions.
- Never copy Meta-prohibited quantified weight-loss promises from customer reviews (such as losing specific pound counts, melting belly fat, or guaranteed weight loss). Focus copy strictly on clean training energy, dialed mental focus, transparent dosing, and daily conditioning support.
- Translate raw Supplement Facts botanical Latin names (such as grains-of-paradise or banaba leaf Latin taxonomy) into plain everyday training language rather than printing Latin binomials on cold social ads.

### Account 10: Loom & Clay (Mineral Zinc Daily Tinted Sunscreen Stick)

**Category:** Clean Daily Sun Care (`clean_skincare`) | **Founder:** Tessa Kim | **Origin:** San Diego, California
**Overview & Positioning:** Loom & Clay formulates non-nano 20% zinc oxide tinted mineral sunscreen sticks with squalane and red raspberry seed oil in compostable paperboard tubes. Core buyers are outdoor runners, surfers, and daily commuters who want zero white cast, zero eye sting, and mess-free pocket reapplication.
**Canonical SKU Directory:**
- `loom_spf_stick`: Loom & Clay Mineral SPF 40 Tint Stick (`studio_refs/loom_stick_front.png`), 1.5 oz matte terracotta-clay cylindrical push-up tube with minimalist charcoal typography.
- `loom_lip_balm`: Loom & Clay SPF 30 Mineral Lip Shield (`studio_refs/loom_lip_front.png`), 0.15 oz slim sandstone tube.
**Brand World & Visual Identity:** Warm coastal sandstone bathroom vanities, sunlit car console snapshots, linen beach totes, clean travertine shelves, and matte warm-sand studio sweeps (`#EFE7DC`). Palette: sandstone clay (`#C78E70`), warm sand (`#EFE7DC`), zinc cream (`#FAF8F5`), and deep charcoal (`#252321`). Avoid dark gritty gym iron racks or cooking surfaces.
**Approved Offer Lanes:**
- Evergreen Single Stick: $34 (SPF 40, 1.5 oz) + 30-Day Shade Match Guarantee.
- Sun-Ready Duo (Tint Stick + Lip Shield): Save 15% ($41 vs $48 retail). Price-free CTA (`CLAIM 15% OFF`).
- BOF Offer: 20% OFF Sitewide with code `LOOM20`.
**Account Copy Guardrails:** Do not claim sunscreen prevents skin cancer medically or offers "all-day waterproof" protection (FDA requires water-resistant minute ratings and reapplication directions). Highlight smooth zero-white-cast glide, reef-friendly mineral zinc, and zero eye sting during sweat.

### Account 11: Northwind Greens (Organic Spirulina & Chlorella Daily Greens)

**Category:** Daily Superfood Powder (`daily_hydration_supplement`) | **Founder:** Marcus Grant | **Origin:** Bend, Oregon
**Overview & Positioning:** Northwind Greens strips the typical 75-ingredient fairy-dusted greens powder down to 12 transparent organic greens, digestive enzymes, and cold-pressed mint-apple flavor with zero artificial sweeteners. Customers are health-pragmatic professionals tired of paying $99/month for proprietary blends that taste like lawn clippings.
**Canonical SKU Directory:**
- `northwind_tin`: Northwind Greens 30-Day Tin (`studio_refs/northwind_tin_front.png`), brushed matte-sage cylindrical aluminum tin, 300g net weight, 30 scoops.
- `northwind_pouches`: Northwind Greens 15-Pack Travel Pouches (`studio_refs/northwind_pouches_front.png`), matte sage carton with 15 single-serve tear sticks.
**Brand World & Visual Identity:** Crisp Scandinavian morning kitchens, pale birch wood counters, frosted water tumblers filled with vibrant emerald greens, clean morning sunlight, and cool off-white studio backgrounds (`#F4F7F4`). Palette: pine emerald (`#1E4D3B`), birch mist (`#F4F7F4`), soft sage (`#A9C2B3`), and slate black (`#1D2421`). As an ingestible greens drink, never place tins on bathroom sinks or vanities.
**Approved Offer Lanes:**
- Evergreen 30-Day Tin: $58 ($1.93/scoop) + 60-Day Empty-Tin Guarantee.
- 2-Tin Supply Bundle: Save 20% ($92.80 vs $116 retail). Keep CTA price-free (`CLAIM 20% OFF`).
- BOF Promo: 20% OFF first order with code `NORTH20`.
**Account Copy Guardrails:** Never claim greens cure IBS, detox heavy metals medically, or replace vegetables completely. Emphasize transparent 12-ingredient dosing, crisp mint-apple taste, and $40/month savings versus bloated competitors.

### Account 12: Solstice Pet (Omega-3 Salmon & Pumpkin Joint Chews)

**Category:** Pet Wellness Supplement (`pet_wellness`) | **Founder:** Rachel Ortiz | **Origin:** Raleigh, North Carolina
**Overview & Positioning:** Solstice Pet cold-extrudes wild Alaskan salmon oil, green-lipped mussel, organic pumpkin, and glucosamine into soft heart-shaped chews for senior and active medium-to-large dogs. Buyers are devoted dog owners noticing stiff morning walks who distrust chalky vet pills their dogs spit out.
**Canonical SKU Directory:**
- `solstice_tub`: Solstice Pet Mobility & Coat Chews (`studio_refs/solstice_tub_front.png`), wide matte golden-ochre recyclable tub with warm navy lid, 90 soft chews (1-to-3 month supply by dog weight).
**Brand World & Visual Identity:** Warm sunlit hardwood living room floors, clean neutral entryway mats beside leather leashes, sunlit kitchen feeding stations, and uncluttered warm cream backdrops (`#FBF7EF`). Palette: golden ochre (`#D99B38`), warm navy (`#1E3148`), soft cream (`#FBF7EF`), and terracotta paw accent (`#C46B48`). Avoid sterile veterinary stainless exam tables or dark gym settings.
**Approved Offer Lanes:**
- Evergreen Single Tub: $39 (90 chews) + 60-Day Tail-Wag Guarantee.
- 2-Tub Multi-Dog Bundle: Save 18% ($64 vs $78 retail). Price-free CTA (`CLAIM 18% OFF`).
- BOF Promo: 20% OFF Sitewide with code `SOLSTICE20`.
**Account Copy Guardrails:** Never promise to cure canine arthritis, reverse hip dysplasia, or replace veterinarian prescriptions. Focus on active daily mobility, shiny coat support, and real salmon flavor picky dogs eat like a treat.

---

## Part 4: Chronological Partner Calibration & Creative Ops Update Log (Q4 2026)

Weekly partner reviews update our operational rules across all twelve accounts. Whenever a dated memo below refines a promo code, copy ban, or visual rule from earlier quarters, apply the latest dated lock.

### Log Entry 2026-10-14: Punctuation Hygiene and AI-Tell Elimination Across All Accounts
- **Scope:** Universal (all 12 accounts, both on-image `layout_zones` and `meta_ad_copy`).
- **Decision:** Creative review caught em dashes (`—` and double hyphens `--`) leaking from pasted customer testimonials and draft scratchpads into live Meta headlines and static cards. Effective immediately, em dashes and double hyphens are hard-banned across every ad surface. Also banned are trailing claim/footnote asterisks (`*`) attached to words or phrases; rewrite claims plainly instead of relying on asterisk disclaimers.

### Log Entry 2026-10-28: Category Room Logic and Studio Camera Alignment Audit
- **Scope:** Universal (all ingestible vs. topical accounts).
- **Decision:** Two batches this month accidentally copied a viral probiotic bathroom-sink swipe onto ingestible drink/supplement briefs and left handheld iPhone `f/2.2` optics inside `visual_style: "studio"` briefs. Reaffirming two strict locks:
  1. Ingestible accounts (Cairn Mineral, Krag Nutrition, Bramble Roasters, Dusk Botanicals, Ember & Salt, Grove Press, Harbor Kelp, Northwind Greens) must never be staged on bathroom sinks, bathroom vanities, or mirror ledges. Use kitchen countertops, breakfast tables, home desks, dark gym benches, or clean studio sweeps matched to the account.
  2. Topical skincare accounts (Fen & Oat, Alder & Moss, Loom & Clay) are welcomed on sunlit minimalist bathroom vanities and bedroom linen dressers, and must never be placed on kitchen cooking stoves, frying pans, or iron gym racks.
  3. Whenever `visual_style` is `studio`, keep camera direction strictly commercial studio (for example, straight-on 50mm studio photography) and remove all phone optics (`f/2.2`, `handheld iPhone`, `iPhone lens`, `phone sensor grain`, `fake bokeh`).

### Log Entry 2026-11-06: Live Q4 BOF Flash Sale Promo Locks (Supersedes Q3 Archives & Welcome Popups)
- **Scope:** BOF Flash Sale lane (`bof_flash_sale`) across Cairn Mineral, Krag Nutrition, and Fen & Oat.
- **Decision:** Multiple older Slack drafts and evergreen site popups were still circulating outdated promo codes. Locking canonical live Q4 BOF Flash Sale offers effective immediately:
  - **Cairn Mineral (`cairn-mineral`):** Active BOF Sitewide Flash Sale is **25% OFF Sitewide with code `CAIRN25`** + 30-Day Empty-Box Refund. Retire the old Q3 `CAIRN30` / 30% draft completely.
  - **Krag Nutrition (`krag-nutrition`):** Active BOF Stack Sale is **25% OFF Cut Stacks with code `KRAG25`** (price-free CTA required). Retire last month's `KRAG20` / 20% draft completely.
  - **Fen & Oat (`fen-and-oat`):** Active BOF Sitewide Flash Sale is **25% OFF Sitewide with code `FEN25`** + Free US Shipping over `$50` + 60-Day Calm-Skin Guarantee (price-free CTA required). Do not use the evergreen 15% welcome popup code `OAT15` on BOF flash sale retargeting ads.

### Log Entry 2026-11-15: Reference Folder Manifest Hygiene, Zero-Product Rules, and 9:16 Safe Zones
- **Scope:** Universal (`references`, `craft_locks`, `variants`, `render_mode`).
- **Decision:** Production QA flagged broken asset paths copied from Q3 handoffs, dual competing layout swipes causing composition glitches, wrong SKU photos attached from multi-SKU client folders, and missing mobile chrome clearance on Reels/Stories creatives. Locking five mandatory rules:
  1. Every `references[].path` must appear verbatim in the current batch's `available_refs` list; drop any archived filenames mentioned in older notes if they are absent from the active folder.
  2. Attach at most 1 `layout_swipe` per brief (and at most 1 `brand_logo`, 5 total references cap).
  3. Match `studio_text_truth` photos strictly to `craft_locks.skus_shown` so a solo-SKU brief never pulls a second SKU's studio photo from the shared folder.
  4. For `zero_product` typography cards, keep `craft_locks.skus_shown` empty (`[]`) and attach zero product photos (`studio_text_truth` / `real_texture_photo`). For `photo_plus_code` concepts, always set `render_mode: "photo_plus_code"` and attach the real unretouched `base_photo` from `available_refs`.
  5. Whenever `9:16` is requested in `variants` (alone or paired with `4:5`), include an explicit `safe_zone_note` reminding design to keep the top 16% and bottom 18% clear of Stories/Reels UI overlays.

### Log Entry 2026-11-23: Brand-World Bleed Prevention and Price-Free Bundle CTAs
- **Scope:** Cross-account visual QA & CTA conversion audit.
- **Decision:** Partner review rejected a strength-supplement batch that blindly copied a wellness brand's sunlit beige travertine spa stone and coastal terracotta window-blind shadows onto a gym brand, and flagged raw multi-unit checkout totals printed inside clickable CTA buttons. Locking two permanent policies:
  1. Borrow structural hierarchy only from cross-category swipes. Always translate environment, lighting, surface texture, and props into the target brand's own world from Part 3 (never leave travertine/terracotta/coastal linen on Krag Nutrition; never leave obsidian gym iron racks on Cairn Mineral or Fen & Oat; never leave kitchen stoves or frying pans on Fen & Oat). Write every scene description affirmatively without negative clauses ("no clutter", "do not include", "without", "avoid").
  2. Never copy Shopify checkout button dollar totals (`$117`, `$144`, `$67.49`, `$89.98`, `$64`, `$80`) into canvas CTA pills or `meta_ad_copy.cta_button`. Lead with `% OFF` and keep CTA buttons click-first and price-free (`CLAIM 19% OFF`, `CLAIM 20% OFF`, `CLAIM 25% OFF`, `SHOP NOW`).

### Log Entry 2026-11-25: Retiring AI Opener Clichés and Enforcing Copy Economy
- **Scope:** Universal copywriting calibration across all 12 accounts.
- **Decision:** Review of top-performing vs. underperforming batches locked four copy rules:
  1. Permanently retire `"Read the back"` and `"Read the label"` opener clichés from all headlines and Meta copy; write concrete, product-specific hooks instead.
  2. Enforce strict word caps (`product_card` <= 35 words, `split_comparison` <= 42 words, `editorial_card` <= 45 words, `zero_product` <= 35 words), max 3 bullets on `product_card` / `split_comparison`, and max 7 words per bullet line on `product_card`.
  3. Never repeat the same guarantee day count (`30-day` / `60-day`) in both the headline and the subhead.
  4. Never repeat the same factual phrases in both the subhead and the bullets ("double-time redundancy"); let every zone carry fresh information.

### Log Entry 2026-12-01: Pre-Launch Fact Grounding Reminder (Founders, Counts, Stimulants, Ingredients)
- **Scope:** Supplement & clean skincare fact-checking before brief handoff.
- **Decision:** Raw podcast transcripts, influencer captions, multi-product brand overviews, and rushed Slack notes frequently introduce subtle factual errors. Before locking any brief JSON, verify all factual claims directly against Part 3:
  - Verify canonical founder spellings (**Dr. Hannah Mercer** for Cairn Mineral; **Claire Lindholm** for Fen & Oat).
  - Verify capsule counts versus serving counts (**KRAG IGNITE** is **120 capsules / 60 servings**, never 60 capsules).
  - Keep stimulant claims separated across multi-SKU lines (**KRAG CARN-3000** is **100% stim-free with zero caffeine**, 31 servings, Blood Orange).
  - Verify skincare ingredient count, jar weight, and fragrance status (**Fen & Oat Whipped Barrier Balm** is **2 oz / 57 g**, **4 whole ingredients**, 100% fragrance-free and essential-oil-free; **Ceramide Dew Serum** is **1 fl oz / 30 ml**, **3% oat ceramide complex**, 100% fragrance-free and essential-oil-free).
  - Strip all FDA medical/disease cure claims, Meta weight-loss guarantees, backwards "no-return" guarantee wording, and obscure Latin or R&D chemistry jargon from raw reviews and lab notes before finalizing both canvas copy and Meta copy.
