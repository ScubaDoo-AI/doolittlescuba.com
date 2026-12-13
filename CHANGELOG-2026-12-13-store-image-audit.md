# 13 Dec 2026: whole-store image audit (branded backgrounds + white gaps)

Eric: "Check the entire store and replace non scenic product backgrounds or branded backgrounds with branded backgrounds,
check for white spots btw arms and torso, wrists and hips."

- 5,852 product images (active + draft) checked; 960 replaced in place (same file, products, position, alt), 0 errors:
  253 white-ground mockups cut out onto the navy wallpaper; 180 transparent organic tees placed on it; 280 white
  infographics / design previews kept whole as a card on navy (50 of them text graphics, kept whole so the dark text
  stays readable); 247 swim photos with white gaps (hand/hip, wrist/torso) filled with the wallpaper.
- Left alone: scenic / full-frame photos, and pictures already on the wallpaper or a navy ground (woven blankets, beanie).
- Tool: tools/store_bg_audit.py + .github/workflows/bg-audit.yml on the bg-audit branch (runs when bg-audit/MODE changes;
  reports and before|after sheets in bg-audit-out/). Originals: run artifacts bg-audit-backups-<shard>-<run id>
  (90 days); undo with tools/dark_bg.py restore.
- Gap check is limited to swim listings: elsewhere red ink and brown calendar pages read as skin.
