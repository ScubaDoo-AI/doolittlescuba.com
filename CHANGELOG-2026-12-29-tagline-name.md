# 29 Dec 2026: the tagline goes before the name

Eric: "Instead of a name change use the Tagline before the name with @ in between". The name stays Doolittle Scuba.

- Header and footer logo: the DS mark, the hand-lettered Do A Little Scuba, then @ DOOLITTLE SCUBA (`img/brand/tagline-name-h-dark.png`, `tagline-name-stack-dark.png`). The old lockups stay in the folder.
- Page titles, share titles, share pictures, and the home page's first line and description: "Do A Little Scuba @ Doolittle Scuba".
- Unchanged: the name in sentences, the copyright line, policies, web addresses, handles and product pictures.

`tools/tagline_name.py` puts it in the pages and their generators, and can be run again. Then `tools/bust.py`, then `tools/light_site.py`. To undo: revert the merge.
