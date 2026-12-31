# Custom orders pipeline

Custom shirts bought on DoolittleScuba.com become **Printful drafts automatically**.

Three products are in the job:
- the **Make it yours tee**;
- the **Make it yours cap** (Flexfit 6277, embroidered);
- the **personalized Surface Interval name tees**, regular and organic. These are the 39 designs: Self-Logged, Buddy Check, Buddy System, Till Surface Do Us Part and Master Class.

One Shopify order makes one Printful draft, whatever mix of custom lines it has. Nothing prints and nothing is charged until Eric checks and confirms a draft.

## Flow

1. A buyer designs a shirt on **/custom/** ("Make it yours") and clicks **Add to cart**. The page posts to `doolittlescuba.myshopify.com/cart/add`:
   - The variant is **tier A**, or **tier B** when the design adds a line.
     - Tier A: SKU `DS-MYA-T-<size>`.
     - Tier B: SKU `DS-MYB-T-<size>`.
   - The design goes in the line property `_design` (a query string: colour, back, chest, sleeve, upper, text…).
   - The line also carries "Your design" and "Mockup", which the buyer sees.
2. The GitHub workflow **Custom orders** runs every 15 minutes (`.github/workflows/custom-orders.yml` → `tools/custom_order.py`):
   - Reads paid orders through the Doolittle Order Bot app.
   - Skips any order Printful already has (external id `MY<order number>`).
   - Renders the print files.
     - Make it yours: `tools/custom_tee.py` (front / back / sleeves, 12 × 16 in and 3.5 × 4 in).
     - Aquatic name tees: `tools/aquatic_print.py`, with the names the product page collected ("Name on the shirt", "Diver 1/2", "Husband/Wife"). Front + back, full area.
   - Uploads them to Shopify Files.
   - Creates a **Printful v2 DRAFT**: Comfort Colors 1717, or Stanley/Stella STTU169 for organic Aquatic tees; DTG.
   - Skips an order that was already sent by hand with `aquatic_order.py`.
3. The workflow opens **one GitHub issue per draft or hold**. The issue has no buyer data, because the repo is public.
4. Eric checks the draft in Printful and confirms it. He can do this in the Printful dashboard, or with the workflow: mode `confirm` + `printful_id`.

## Caps and the digitization fee

Eric's rule (14 Nov): pass the digitizing charge to the customer the first time a design is stitched.
- **The fee is Printful's own digitization charge + $0.50.** Printful charges $6.50 for the first new embroidery file and $2.95 for each further one.
- **It is charged once per design, however many caps.** 5 identical caps pay 1 fee. The same artwork on a cap and on a jacket is 2 digitizations, so 2 fees.
- **Shopify product:** "Embroidery digitization — one time per design" (handle `embroidery-digitization`, product 10434482700474). It ships nothing.

| SKU | Covers | Price |
|---|---|---|
| `DS-DIGI-1` | 1 new placement | $7.00 |
| `DS-DIGI-2` | 2 new placements | $9.95 |
| `DS-DIGI-3` | 3 new placements | $12.90 |

**What counts as new on a cap.** Only **"Your line"** creates a new stitch file. It can go on the front, the back, or both (both = 2 placements).
- These reuse existing catalog cap files, so they carry no fee:
  - site blocks;
  - The Mark, the Seal, the Stack and the Wordmark fronts;
  - the side DS mark;
  - the "DO A LITTLE / SCUBA" back;
  - a DS mark on the back (the side file).

**Cap branding (Eric, 14 Nov):**
- Every custom cap carries Doolittle Scuba branding: a DS front (The Mark, Seal, Stack or Wordmark) or the DS mark.
- **The DS mark on the side is preferred.** It is the default, and the page puts it there whenever branding is missing.
- No seal on the side; the side is the DS mark or nothing.
- A customer logo (front or back) always gets the DS mark on the side.
- The job holds a cap with no branding.

**Logo caps** stay a **wholesale quote by email**. The page and the quote state the logo's digitization (the same rule, once per design, and not again for a logo already digitized).

**On /custom/:**
- Cap quantities are entered per size, S/M and L/XL.
- **Add to cart** adds the cap lines (tier A $40, tier B $41 with a line). It also adds **one** `DS-DIGI-n` line for the design.
- A back line over about 20 characters disables Add to cart. The back is 2 in wide and letters must be at least 0.25 in tall.

**The job (`tools/custom_cap.py`):**
- Sends catalog files by their CDN URL and new text files once per design. The S/M and L/XL lines share the same upload, so Printful digitizes once.
- Uses thread colours as a layer option, flat (no 3D puff).
- Checks the fee:
  - **missing or short:** the order is held (`fee`);
  - **paid twice** (the same design added to the cart twice): the draft goes ahead, and the issue says how much to **refund**.

## Shipping and tracking back to Shopify (14 Nov)

The drafts are made through Printful's API. Printful's Shopify integration therefore doesn't know they belong to a Shopify order, and the custom products sit at "Shop location", not Printful. Without help, the Shopify order would stay Unfulfilled and the buyer would never get a shipping email.

**`tools/custom_fulfil.py`** fixes this. It runs every 15 minutes in the same workflow, after the drafts:
- It finds paid orders from the last 45 days with unfulfilled custom lines, and their Printful order (`@MY<n>`).
- For each Printful shipment, it looks up the lines that shipment carried. Each Printful item's external id is its Shopify line id.
- It creates a Shopify fulfillment for those lines with the carrier, tracking number and link. Shopify emails the buyer.
- The digitization fee line closes with the first cap shipment.
- It is idempotent: only remaining quantities are fulfilled.
- It needs `read/write_merchant_managed_fulfillment_orders` on the Order Bot app (granted 14 Nov).

Regular (synced) shirts in the same order are left to Printful's own integration.

## Policies and the daily reminder (14 Nov)

**Policies:**
- The refund and shipping policies now cover personalized and custom items:
  - no change-of-mind returns;
  - we print exactly what's typed, with a 12-hour window to fix a typo;
  - long names are fitted as agreed;
  - every design is reviewed by hand and offensive text may be declined (refunded);
  - the digitization fee is refundable until production;
  - a misprint is remade free;
  - custom items ship in 3–8 business days.
- The text lives in `policies/*.html` and is pushed by Actions → **Policy push** (`tools/policy_push.py`, dry run by default, old text kept as an artifact).

**Daily reminder:** **Custom drafts reminder** (`tools/custom_reminder.py`) runs every morning at 12:23 UTC.
- If custom drafts are waiting at Printful, it opens or comments on the issue "Custom drafts waiting for approval", listing order, Printful id and hours waiting (⚠ past a day).
- It closes the issue when none are left.

## Shipping rates for custom items (14 Nov, option B)

**Problem:** the custom products are stocked at "Shop location", so they had fallen into Shopify's General profile: $8 Standard, free Standard on orders of $70+, $15 Express. Regular shirts and caps charge Printful's rates.

**Why not Printful's profiles:** they only cover the Printful location, so the custom items can't join them.

**What was done instead:** `tools/ship_profiles.py` (Actions → **Shipping profiles (custom items)**) made two profiles at Shop location, US only, with Printful's US prices:

| Profile | Covers | Standard | Express |
|---|---|---|---|
| Custom tees (made to order, Printful rates) | 540 variants: 78 name tees + Make it yours tee + the 10 series custom tees (22 Nov) | $4.95 | $9.99 |
| Custom caps (made to order, Printful rates) | 4 variants: Make it yours cap | $4.69 | $11.99 |

- **Re-run** the job after adding personalized products. It only moves what isn't in yet.
- **Digitization fee:** ships nothing and stays where it is.
- **General profile:** keeps its free-over-$70 rate for the 22 variants still in it.

## Holds

Some orders need a person, so the pipeline sends nothing to Printful and reports the reason (`reason_kind`) instead:

| reason_kind | When |
|---|---|
| logo | The chest is a customer logo. These are wholesale quotes, so they are never automatic. |
| home-port | A Home Port design. |
| no-design | The line has no `_design` property. |
| name | An Aquatic name tee with a missing name, or a name too long (12 characters for one name, 10 each for two). |
| fee | A cap design with a new line but no digitization fee in the order. |
| cap-text | A cap line too long to stitch at the 0.25 in letter floor. |
| no-address | No shipping address could be read. |
| other | Invalid input: a design the page doesn't offer. |

## Design rules

- **Custom logo / artwork on the chest:**
  - The **DS mark goes on the sleeve**.
  - **No shark signature** on these shirts.
  - The page enforces both rules, and so does `custom_tee.py`.
- **Logo shirts are for wholesale and dive shops:**
  - /custom/ shows "Wholesale quote" instead of a price, and asks for the shop name.
  - The request is emailed to shop@doolittlescuba.com.
  - There is no Add to cart.
  - Wholesale pricing and minimums are not set yet. Eric decides these.
- **Light shirts:** white marks are recoloured navy, and the Signature / Off-World masters use their light versions.

## Running it by hand

| Mode | What it does |
|---|---|
| `dry` (input `days`) | Renders and reports only: no upload, no Printful. |
| `run` (optional `order`) | Drafts what is new. |
| `confirm` + `printful_id` | Confirms a checked draft. **This starts production and charges the card.** |

## Phases

1. **Make it yours tee** is live (drafts only).
   - First dry run: 13 Nov, run 43556984598. It succeeded and found no custom orders in 60 days.
2. **Personalized Aquatic tees** are live (drafts only), as of 13 Nov.
   - Tested locally on fake orders: single name, two-name organic, mixed with a Make it yours tee, a missing name and a long name.
3. **Make it yours cap** is live (drafts only), as of 14 Nov, with the digitization fee.
   - Tested locally:
     - a two-line cap in S/M + L/XL with the fee paid;
     - a missing fee (held);
     - a fee paid twice (refund flagged);
     - a site cap with no fee;
     - a cap + tee order;
     - a logo cap (held).
   - The page was tested in headless Chrome: 5 caps + $9.95 = $214.95, and one fee line is posted.

## Before the first real order

- [x] Name fields on every name tee. The live theme's `product.personalized` template carries the "Personalize (names)" block; it reads the `personalize:1 / buddy / couple` tags.
  - The 39 regular tees already used it.
  - The **39 organic twins did not**: their template suffix was empty, so no name boxes showed. All 39 were set to `personalized` on 14 Nov, 05:50.
- [x] Name rules on the product page (Eric, 14 Nov). `shopify-theme/blocks/aquatic-personalize.liquid`:
  - **Missing names:** a name can't be missing. Every add-to-cart path is guarded with a note, and express checkout is hidden on name tees.
  - **Long names:** allowed up to 20 characters (one name) or 16 each (two names). The standard is 12 / 10.
    - Past the standard, the page explains the resize or two-line setting and what it can mean (smaller letters, a different line break, the joke sitting lower).
    - The buyer must tick to agree, which adds the property **Name fit**.
  - **Live since 14 Nov, 06:25.** The Order Bot app V3 has `read_themes` + `write_themes`. Pushed with Actions → **Theme push** (run 43589832784) to the live theme "Horizon — Doolittle Scuba (Home Port map v2)". The checksum matches the repo file. The old block (3,409 chars) is in that run's `theme-backups` artifact.
- [x] **Name rules** (Eric, 14 Nov, 06:32–06:33). `tools/name_rules.py`; page asset `shopify-theme/assets/ds-name-rules.json`.
  - **Format:** letters (accents allowed), numbers, and hyphens or apostrophes between letters (Mary-Jo, O'Brien, O'Neil-Smith). ' and ’ are both accepted; ’ is printed (06:39).
  - **Spaces:** one at most, so one or two words (John Eric).
  - **@:** the only special character, and only at the start (@name).
  - **Language:** no vulgarity, profanity or slurs.
    - Word list: better-profanity 0.7.0 (MIT), curated. Real names and harmless words are allowed (Dick, Willy, Wang, Dong, Massa, Seaman, god, rum, …).
    - Look-alike digits are read as letters (0→o, 1→i, 3→e, 4→a, 5→s, 7→t).
    - Doubled letters are collapsed.
    - A short list of the worst words is caught even inside a longer name.
  - **Where it runs:** the page blocks the cart with a message as the buyer types. `aquatic_print.clean_name` holds any order that still breaks a rule (`name`). The issue never echoes the name.
- [x] **Fit and flag (job):**
  - `aquatic_print.fit_report()` compares the buyer's names with a standard-length name.
    - Front shrinks to 80 %, then the line wraps to two lines instead. Back wraps and shrinks.
    - Below 60 % the order is held for a hand edit.
  - Any change is a **design edit**: the Printful item is named **⚠ DESIGN EDIT · …** and the GitHub issue title ends **· ⚠ DESIGN EDIT**. The issue lists what changed (no names, public repo).
- [x] Language check on the Make it yours "Your line" (tee and cap): the same word list, words only (punctuation is fine). Spelled-out letters (F.U.C.K) are caught; phrases are not joined across words ("Push it" passes). On the page the button is disabled with a note, and the job holds the order. The site copy of the rules is `js/ds-name-rules.json`.
- [ ] First real shipment: check that the Shopify order turns Fulfilled with tracking and the buyer gets the email.
- [ ] One test name-tee order: check the names arrive as line properties and the job drafts it.

- [ ] Place a test order through Add to cart. This needs the storefront password preview or the launch.
- [ ] Check that the order query can read the shipping address. Protected customer data may hide it; if so, the order is held as `no-address`.
- [ ] Check that Printful accepts v2 API orders on the Shopify-connected store.
- [ ] First cap draft:
  - check that Printful places the catalog files as the synced caps do (position = file size, fitted to the area);
  - check whether reusing a catalog file's URL is charged digitization again. If it is, the fee rule needs a look.
- [ ] Make sure the Make it yours products' Printful sync variants are ignored. (The 39 Aquatic name tees are already ignored: `printful_link.py --only aquatic`.) If they aren't, Printful auto-imports a blank duplicate order.

## Trigger from Shopify (D16) — live since 16 Nov, 20:51 ET

GitHub runs the 15-minute schedule only every 4–7 hours on this public repo, so a Shopify webhook now starts the job the moment a custom order is paid. The schedule stays as the backup.

**How it works.** Shopify can't call GitHub directly (its webhooks carry no auth header; Flow's "Send HTTP request" is Grow-plan and up), so a tiny relay sits between them:

Shopify webhook **Order payment** (`orders/paid`) → `https://doolittle-relay.jdoolittle212.workers.dev/shopify` (Cloudflare Worker, free tier) → the Worker checks the `X-Shopify-Hmac-Sha256` signature, since 9 Dec 2026 dispatches every paid order (the fraud gate, `tools/fraud_gate.py`, runs first in the job and sends low-risk orders to Printful), and calls GitHub `workflow_dispatch` on `custom-orders.yml` with `mode=run` and that order number. It stores nothing.

| Piece | Where |
|---|---|
| Worker code | `tools/relay/worker.js`, config `tools/relay/wrangler.toml` |
| Deploy | Actions → **Relay deploy** (`.github/workflows/relay-deploy.yml`): runs on any push to `tools/relay/**` or by hand; deploys with wrangler and pushes the two Worker secrets from repo secrets |
| Repo secrets | `CLOUDFLARE_API_TOKEN` (scoped to this Worker only), `RELAY_GITHUB_TOKEN` (fine-grained PAT, repo `doolittlescuba.com`, Actions: read/write, 1 yr), `SHOPIFY_WEBHOOK_SECRET` (the signing secret under Settings → Notifications → Webhooks) |
| Cloudflare account | Eric's personal Cloudflare account (free plan, $0); account id `4ec8cddacee1f276a838fddcd3350bff`; Worker `doolittle-relay` |
| Shopify webhook | Settings → Notifications → Webhooks → Order payment, JSON, latest API version, URL above |

**Verified 16 Nov 20:51 ET:** Shopify's "Send test notification" reached the Worker (user-agent Shopify-Captain-Hook, topic orders/paid), passed the signature check and got 200 "no custom lines". An unsigned call gets 401 "bad signature"; before both secrets are set it answers 503 "relay not configured".

**Housekeeping.** A second Cloudflare account was created by mistake under the shop@ address, with a sample Worker `flat-glade-38f9`; it holds nothing and can be deleted. If the PAT expires (Nov 2027) the Worker's dispatch returns 502 and Shopify retries; regenerate the token, update `RELAY_GITHUB_TOKEN`, run Relay deploy.


## Series custom tees (22 Nov 2026)

Eric: *"Each product shirt series should offer a custom shirt option any shirt color any design from the series split light and dark."* Picker on the product page, the series price + $5, all five series.

| Product (handle `…-make-it-yours-light-tee` / `-dark-tee`) | Designs | SKU | Price S–XL / 2XL–3XL |
|---|---|---|---|
| Signature Series | 14 | `DS-CU-SIG-<L/D>-<size>` | $47 / $50 |
| Certified-ish | 20 | `DS-CU-CI-…` | $40 / $43 (catalog price, Eric 31 Dec 2026) |
| Off-World Hunt Club | 30 | `DS-CU-OW-…` | $38 / $41 (catalog price, Eric 31 Dec 2026) |
| 1N73LL1G3NC3 | 36 | `DS-CU-N73-…` | off sale since 31 Dec 2026 (drafts), standard colors only |
| Surface Interval · Boat Banter | 20 | `DS-CU-SIB-…` | $38 / $41 (catalog price, Eric 31 Dec 2026) |

- **Light** = the 17 light Make it yours colours with dark ink (the catalog light-line files); **Dark** = the 18 dark colours with white ink (the dark-line files). 1N73LL1G3NC3 and Boat Banter only exist as dark-shirt art: their light shirt is the same art recoloured (`series_custom.light_ink`: white/grey ink → navy, coloured ink a shade deeper, red kept), rendered and uploaded when the draft is made; the sleeve mark becomes the navy-and-red one.
- **Product page:** theme block `ds-series-custom` on template `product.series-custom` (tags `series-custom`, `series-custom:<sig|ci|ow|n73|sib>`, `tone:light|dark`, plus the series tag so each sits in its series tab). Data `assets/ds-series-custom.json` (`tools/series_custom.py --data`), previews `img/custom-series/<slug>-<l|d>.webp` (`--previews`). Line properties: `Design`, `Shirt colour`, `_design`, `_colour`. `?design=<slug>&colour=<slug>` preselects.
- **Job:** `custom_order.py` kind `ser` → `series_custom.resolve()` → one Printful catalog item: Comfort Colors 1717 in the chosen colour, the catalog print files at their catalog positions (DTG). Unknown design or colour → held, reason_kind `no-design`/`other`.
- **Shipping:** all 60 variants are in the "Custom tees" profile. In the General profile they were unavailable to US buyers (the theme showed "Unavailable"); the profile fixed it.
