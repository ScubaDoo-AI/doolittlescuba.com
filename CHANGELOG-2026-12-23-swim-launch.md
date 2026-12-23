# 23 Dec 2026: all swimwear on sale

Eric, 23 Dec, 5:29 PM ET: "Launch the bathing suits".

- 644 suits opened: 246 His & Hers (A Tale Of), 198 more pieces for her, 200 Freedom Of. `hold:coming-soon` removed by Launch hold, mode `swim-open`
  (`tools/swim_launch.py`; list `tools/data/swim_launch.json`). Every product page was read back: every size can be bought.
- The 273 PrintKK suits moved from the General shipping profile to a new one, "PrintKK: Swimwear" (US, $9.64 an order, the same rate).
  On the General profile the shop page showed them as sold out, although they are not stock-tracked. They now sell at zero stock (made to order);
  paid orders go through `tools/printkk_order.py`.
- Weights set to 1 lb on 1,653 sizes, as the shipping bands need; the board shorts of the 41 pairs were at 1 oz.
- Added to Headless, Shop, Facebook & Instagram, TikTok and Google & YouTube.
- Site: `/swim/` and the status strip no longer say Coming soon for swim. Shop total 1,728.

Undo: Actions, Launch hold, `swim-hold` (all, or handles) puts the hold back.
