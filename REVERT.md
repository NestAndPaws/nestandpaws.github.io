# Revert guide: Oct 2026 redesign

Pre-redesign state is the git tag `pre-redesign-2026-10-16` (commit 1b30fb7).

## Full revert
    git revert --no-commit pre-redesign-2026-10-16..HEAD && git commit -m "Revert redesign"
or restore any single file: `git checkout pre-redesign-2026-10-16 -- shared.css renter.html`

## What the redesign changed
- `shared.css`: rewritten (glass nav, collection header, cards, footer, guide jump bar, scroll reveals, view transitions).
- Every `.html` page: one shared nav and footer (`tools/redesign.py`).
- Category pages: header without emoji, cards rebuilt from `products.js` (adds 12 under-$25 picks the old JS showed), JSON-LD rebuilt, client-side re-render script removed.
- Product pages: link `/shared.css`, old nav CSS removed, crumbs added.
- Home: trust strip replaces the scrolling ticker.

## Guide hero test (lifestyle scene)
Heroes are optional and file-gated. A guide shows a hero only if `images/guides/hero/{slug}.jpg` exists.
- Keep the old illustrated look: delete those files and run `python3 tools/build_guides.py && python3 tools/redesign.py`.
- Pre-test guide cards used product illustrations in `images/guides/{product}.jpg` (unchanged).

## Rebuild order
`build_home.py`, `build_guides.py`, `redesign.py` (all idempotent).

## Round 3 (Oct 16, 2026)
- Hero captions/AI pill removed. Heroes are file-gated: images/guides/hero/{slug}.jpg, no caption, none going forward.
- 7 new guides (tools/guides/*.json) with Gemini heroes; guides index now image cards; home guide cards use heroes.
- Home hero: 10 floating product images (extras hidden under 1180px; all hidden under 760px). Trust strip replaces "Not tested by us". "Home & Kitchen" label.
- barn-door-hardware moved from renter to home.
- Revert this round: git revert <this commit>. Full rollback: tag pre-redesign-2026-10-16.

## Fashion build, Oct 20, 2026 (branch `fashion-build`, not pushed until Vatsal says "push")
- New `fashion` category: `fashion.html`, nav and footer link on every page, home tile, sitemap entry (`tools/redesign.py`, `seo_postprocess.py`, `build_home.py`).
- 10 new products prepended to `products.js` (category `fashion`) plus 10 product pages, images and crops.
- 2 new guides: `guides/fall-outfit-ideas-for-women.html`, `guides/fall-outfit-ideas-for-men.html` (JSON in `tools/guides/`), 12-look galleries and hero images.
- `tools/build_guides.py`: look-book gallery block, and the deposit-safe footnote now shows only on guides with safe scores.
- Revert: `git revert` the fashion commits, or `git checkout main -- <file>`.

## Oct 22, 2026: Kids fall guide
Added `guides/fall-outfit-ideas-for-kids.html` (from `tools/guides/fall-outfit-ideas-for-kids.json`), 5 products appended to `products.js` (category fashion), their product pages and images, 12 look images, hero, and crops.json entries. Revert: `git revert <commit>` or delete those files and re-run the build order.

## Oct 25, 2026: Bedroom wall paint colors look-book guide
Added `guides/bedroom-wall-paint-colors-on-paneled-wall.html` (from `tools/guides/bedroom-wall-paint-colors-on-paneled-wall.json`), 8 look images and a hero (`images/guides/looks/...`, `images/guides/hero/...`), 2 pick thumbnails, guides index and sitemap entries. No `products.js` change. Revert: `git revert <commit>` or delete those files and re-run the build order.

## Oct 26, 2026: guide "6 Bedroom Furniture Styles in One Room"
Adds guides/bedroom-furniture-styles-one-room.html, tools/guides/bedroom-furniture-styles-one-room.json, hero + 6 look images, 2 pick thumbs; updates guides/index.html, sitemap.xml; tools/build_guides.py gets optional `cta_text` and `how_note` flags (default unchanged). Revert: `git revert <this commit>`.

## Oct 26, 2026: guide "6 Living Room Furniture Styles in One Room"
Adds guides/living-room-furniture-styles-one-room.html, tools/guides/living-room-furniture-styles-one-room.json, hero + 6 look images, 2 new pick thumbs (hipiwe, enjoybasics; command pack thumb already existed); updates guides/index.html, sitemap.xml. No products.js change. Revert: `git revert <this commit>`.
Same day: footer note no longer mentions Amazon (tools/build_guides.py, tools/redesign.py; all rebuilt pages, one line each). Revert: `git revert <this commit>`. Not changed: start-here.html body text and the product button links (they go to amazon.com/dp pages).

## Oct 27 2026: Idea 2 guide
- Added `guides/empty-room-to-furnished-five-rooms.html` (+ hero, 5 look images, 2 pick images, `tools/guides/empty-room-to-furnished-five-rooms.json`); `guides/index.html` and `sitemap.xml` regenerated.
- Revert: `git revert <this commit>`.

## Nov 1, 2026: Series C capsule guides (Women's and Men's)
- Added `guides/fall-capsule-wardrobe-for-women-625-outfits.html` and `guides/fall-capsule-wardrobe-for-men-625-outfits.html` (+ `tools/guides/*.json`, 12 look images each in `images/guides/looks/...`, 30 pick images each in `images/guides/`). Guides index and sitemap regenerated. No hero image. No `products.js` change and no product pages (deferred).
- `tools/build_guides.py`: `link()` now takes the pick and uses `where_to_buy[0].url` when present (Target), else the plain Amazon link as before. Existing guides unchanged.
- Picks link to Target product pages (target.com/p/-/A-<id>); no affiliate tag, no Amazon wording on the new pages.
- Revert: `git revert <this commit>`.

## Nov 1, 2026 (PM): Series C Kids guide
- Added `guides/fall-capsule-wardrobe-for-kids-625-outfits.html` (tools/guides JSON, 30 Target picks via where_to_buy, 12 looks), 30 pick images (images/guides/kids-*), 12 look images, guides index and sitemap updated.
- Revert: `git revert <this commit>`.

## Holiday gift pack, Wave A (Nov 2, 2026)
- Added 10 gift products (products.js entries with optional `where_to_buy`, product pages, cards on home/pets/renter/under25), 5 guides (gift-ideas-under-25, gift-ideas-under-50, home-and-kitchen-gift-ideas, gifts-for-dog-owners, holiday-gift-ideas-2026 hub with hero), and the hub as the first Featured guide on the home page.
- `tools/build_guides.py`: new `buttons()` renders one "Find it on [Retailer]" button per `where_to_buy` entry (single-entry guides unchanged).
- New `tools/gifts_data.py` and `tools/build_gifts.py` (idempotent) hold the Wave A data and builder.
- Product images are AI-generated concept images (Higgsfield, Seedream 5.0 lite), not listing photos.
- Revert: `git revert <this commit>`; products.js entries are additive.

## Holiday gift pack, Wave B (Nov 2, 2026)
- Added 15 gift products in three price bands (products.js entries with `where_to_buy`, 15 product pages, cards on home/pets/renter, images/web and images/guides), 3 guides (gift-ideas-under-100, gift-ideas-under-200, gift-ideas-under-500) and a refreshed hub (holiday-gift-ideas-2026 now links to them; its picks are unchanged). Guides index, home page guide cards and sitemap updated.
- `tools/build_guides.py`: `buttons()` now also names the retailer for a single `where_to_buy` entry, but only for guides whose slug starts with "gift" (Dyson, Roborock and Bedsure each have one verified retailer). Other guides unchanged.
- New `tools/gifts_data_b.py` and `tools/build_gifts_b.py` (idempotent; reuses `build_gifts.py` helpers).
- Retailer links read on product pages Nov 2, 2026; Amazon ASINs confirmed on product pages. Product images are AI-generated concept images (Higgsfield, Seedream 5.0 lite), not listing photos.
- Revert: `git revert <this commit>`; products.js entries are additive.

## Guides page hero fix (Nov 3, 2026)
- Added 10 missing hero images (images/guides/hero/*.jpg, 1376x768, three-panel from the guide's own AI concept product images) for gift-ideas-under-25/50/100/200/500, home-and-kitchen-gift-ideas, gifts-for-dog-owners and the three fall capsule wardrobe guides. Every guide card on guides/index.html now shows an image: lead card image beside the title, other cards image above (existing CSS, unchanged).
- Fixed holiday-gift-ideas-2026 hero (removed a black bar at the bottom).
- Rebuilt guides/index.html, the 10 affected guide pages and sitemap lastmod via the normal build chain. No CSS or tools changes.
- Revert: `git revert <this commit>`.

## Cozy desk setup guide (Nov 11, 2026)
- New guide: `tools/guides/cozy-desk-setup-power-and-light-upgrades.json` builds `guides/cozy-desk-setup-power-and-light-upgrades.html` (5 picks: Anker Nano Smart Display charger, Mophie 3-in-1, Quntis light bar, BenQ ScreenBar Halo 2, Lofree Flow Lite 100). Rebuilt `guides/index.html` and `sitemap.xml` via the normal build chain.
- New images: 5 pick images in `images/web/` and `images/guides/` (AI concept images, Higgsfield Seedream 5.0 lite, unlimited, no credits) and one hero `images/guides/hero/cozy-desk-setup-power-and-light-upgrades.jpg` (1376x768).
- Retailer links read on the retailer pages Nov 11, 2026 (Amazon, Best Buy, Lofree). Quntis is Amazon only: the Quntis store listing could not be matched to the Amazon model. No tagged links. products.js, product pages and category pages untouched (deferred).
- Revert: `git revert <this commit>`.

## Cozy desk setup: products and button wording (Nov 11, 2026)
- `tools/build_guides.py`: new optional guide flag `name_retailer` shows "Find it on {retailer}" for a single-retailer pick (set on the cozy desk guide only; other guides unchanged).
- Added 4 products via `tools/build_desk.py` (Anker Nano charger, Mophie 3-in-1, BenQ ScreenBar Halo 2, Lofree Flow Lite 100): `products.js` appended (175 entries now), 4 product pages, 4 cards on `home.html`, sitemap rebuilt. Quntis not added (already on site as quntis-monitor-light-bar).
- Revert: `git revert <this commit>`; products.js entries are additive.

## Cozy desk guide: new Quntis and Lofree images (Nov 11, 2026)
- Replaced `images/web/` and `images/guides/` files for `quntis-monitor-light-bar-desk` (new scene: silver-grey monitor, sage wall, birch desk) and `lofree-flow-lite-100-keyboard` (keys now show printed legends). AI concept images, Higgsfield Seedream 5.0 lite, unlimited, no credits. No code or copy changes.
- Revert: `git revert <this commit>`.

## Nov 12, 2026: K1 kitchen cabinet paint guide
- Added `tools/guides/kitchen-cabinet-paint-colors-to-compare.json`, built page `guides/kitchen-cabinet-paint-colors-to-compare.html`, hero `images/guides/hero/kitchen-cabinet-paint-colors-to-compare.jpg`, 8 looks in `images/guides/looks/kitchen-cabinet-paint-colors-to-compare/`, and guide copies of `hrx-adhesive-door-handle.jpg` and `cabinet-organizer.jpg`. Updated `guides/index.html` and `sitemap.xml` (rebuilt). No `products.js` change; picks reuse existing products.
- Revert: `git revert <commit>` for the commit titled "K1 kitchen cabinet paint guide".

## K2 kitchen styles guide (Nov 13, 2026)
- New guide `kitchen-styles-one-kitchen` (tools/guides JSON, hero, 5 looks, 5 existing picks, no products.js change). Rebuilt guides index, sitemap, two product illustrations used by the guide.
- Revert: `git revert <this commit>`.

## K3 front door paint guide (Nov 14, 2026)
- New tips-only guide `front-door-paint-colors-to-compare` (JSON, built page, hero, 8 looks). `tools/build_guides.py` gained optional keys for tips-only guides (compare, compare_title, tips, tips_title, final_title, skipped_title, how_title, meta_count); `tools/build_home.py` reads meta_count. Rebuilt guides index and sitemap. No `products.js` change.
- Revert: `git revert <this commit>`.

## Entryway styles guide (Nov 18, 2026)
- New guide `entryway-styles-one-entryway` (JSON, built page, hero, 6 looks, 4 existing picks re-read on their listings Nov 18, no products.js change). Rebuilt guides index and sitemap; guide copy of `gushbin-brass-key-bowl-entryway.jpg`.
- Revert: `git revert <this commit>`.

## Floor patterns guide (Nov 19, 2026)
- New tips-only guide `floor-patterns-herringbone-chevron-to-compare` (JSON, built page, hero, 4 looks). No products.js change, no build script change. Rebuilt guides index and sitemap.
- Revert: `git revert <this commit>`.

## Bathroom decor styles guide (Nov 19, 2026)
- New tips-only guide `bathroom-decor-ideas-five-styles-one-bath` (JSON, built page, hero, 5 looks). No products.js change, no build script change. Rebuilt guides index and sitemap.
- Revert: `git revert <this commit>`.

## Entryway storage guide (Nov 19, 2026)
- New tips-only guide `entryway-storage-ideas-five-setups-one-entry` (JSON, built page, hero, 5 looks). No products.js change, no build script change. Rebuilt guides index and sitemap.
- Revert: `git revert <this commit>`.

## Wood floor patterns and colors guide (Nov 20, 2026)
- New tips-only guide `wood-floor-patterns-and-colors-six-looks` (JSON, built page, hero, 6 looks). No products.js change, no build script change. Rebuilt guides index and sitemap.
- Revert: `git revert <this commit>`.

## Cozy guides 1 to 3 (Nov 29, 2026)
- Three tips-only guides: dog bed corner, cat window perch, rainy day living room (JSON, built pages, heroes, looks). Guides index and sitemap updated. No products.js change. Entry added Nov 30 (missed at push time).
- Revert: `git revert 5a45a07`.

## Benjamin Moore living room paint colors guide (Nov 29, 2026)
- New tips-only guide `benjamin-moore-living-room-paint-colors-to-compare` (JSON, built page, hero, looks). Guides index and sitemap updated. No products.js change. Entry added Nov 30 (missed at push time).
- Revert: `git revert 2e253a6`.

## Cozy guides 4 and 5 (Nov 30, 2026)
- Two tips-only guides `cozy-bedside-table-ideas-small-bedroom` and `bookshelf-reading-nook-ideas` (JSON, built pages, heroes 1376x768, 2 looks each at 800x1200). `guides/index.html`: two cards and JSON-LD inserted by hand (a full rebuild drops the hand-built Benjamin Moore card). `sitemap.xml`: 2 lines. No products.js change, no build script change.
- Revert: `git revert 45cc405`.

## Behr living room paint colors guide (Dec 1, 2026)
- New tips-only guide `behr-living-room-paint-colors-2027` (built page, hero 1376x768, 8 looks at 800x1200). `guides/index.html`: one card and JSON-LD entry inserted by hand. `sitemap.xml`: 1 line. No products.js change, no build script change.
- Revert: `git revert` the commit titled "Guide: Behr paint colors 2027, 8 living room colors on one wall (tips only)".

## Valspar living room paint colors guide (Dec 1, 2026)
- New tips-only guide `valspar-living-room-paint-colors-2027` (built page, hero 1376x768, 8 looks at 800x1200). `guides/index.html`: one card and JSON-LD entry inserted by hand. `sitemap.xml`: 1 line. No products.js change, no build script change.
- Revert: `git revert` the commit titled "Guide: Valspar paint colors 2027, 8 living room colors on one wall (tips only)".

## Front door paint colors for a red brick house guide (Dec 6, 2026)
- New tips-only guide `front-door-paint-colors-red-brick-house` (built page, hero 1376x768, 8 looks at 800x1200). `guides/index.html`: one card and JSON-LD entry inserted by hand. `sitemap.xml`: 1 line. No products.js change, no build script change.
- Revert: `git revert` the commit titled "Guide: Front door paint colors for a red brick house, 8 colors on one door (tips only)".

## Dining room paint colors guide (Dec 9, 2026)
- New tips-only guide `dining-room-paint-colors-one-table-wall` (built page, hero 1376x768, 8 looks at 800x1200). `guides/index.html`: one card and JSON-LD entry inserted by hand. `sitemap.xml`: 1 line. No products.js change, no build script change.
- Revert: `git revert` the commit titled "Guide: Dining room paint colors, 8 colors on one table wall (tips only)".

## Dining room styles guide (Dec 10, 2026)
- New tips-only guide `dining-room-decor-ideas-six-styles-one-room` (built page, hero, 6 looks), one card on guides/index.html, one sitemap line. No products.js or build script change.
- Revert: `git revert <this commit>`.

## llms.txt rewrite (Dec 10, 2026)
- Rewrote `llms.txt` to the guides-first description with the full guide list. No page, script or products.js change.
- Revert: `git revert` the commit titled "llms.txt: rewrite for the guides-first site".

## Site copy aligned to the guides-first strategy (Dec 10, 2026)
- Home, guides index, About, Start here, footer tagline, five first-person product titles, one beauty outcome line, guide headings and test notes moved off first-person "I", "See it on Amazon" to "Find it on Amazon", removed "Links go to Amazon", matching tools/ build strings.
- Revert: `git revert` the commit titled "Site copy: align with guides-first strategy".
