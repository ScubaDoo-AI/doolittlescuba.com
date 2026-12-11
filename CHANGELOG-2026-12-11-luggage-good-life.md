# 11 Dec 2026: The Good Life luggage covers, Coming soon

Eric: "Add to shop and website as coming soon" (the Good Life luggage covers).

- /luggage-covers/: new sixth set, The Good Life (DS-LC-40, 42-51; 41 Yacht Club was cut). 50 covers now, every card "Coming soon". Images img/lc/ds-lc-NN-front-back(-t).webp, the face of the front beside the face of the back, with the edge construction just past the folds.
- tools/luggage_covers.json: 11 entries, set "The Good Life", handle = the Shopify handle (used once "live": true).
- tools/luggage_covers_page.py: the set, the lede; fixed the Sizes line in the specs (it had the "Fits" text pasted into it four times).
- Home deck tile and tools/home_collections.py: 50 designs.
- Shop: published from PrintKK (so orders route to PrintKK), then set ACTIVE with coming-soon + hold:coming-soon, inventory 0, policy DENY, in the Luggage Covers collection. See the project doc for IDs.
