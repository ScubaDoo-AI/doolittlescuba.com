# 23 Dec 2026: the light website

Eric: "create a light themed website use the light catalog"

- Colors, type and water follow the Light merchandise catalog: pale paper, navy ink, dive flag red, a dark water band at the top and foot, sunlit shallows behind the page openers.
- `css/light.css` holds the whole look. It applies only where a page carries `data-theme="light"`.
- `img/light/` holds light copies of the product pictures. The shop's own pictures are not changed, and the originals stay in the repo.
- Flat art (beach towels, luggage covers, coastal maps) is left as it is.
- Search and share pictures (meta tags, JSON-LD) keep the original addresses.
- Phones: the collections tabs on the home page no longer run off the side.

## Working with it

1. Before running any page generator: `python3 tools/light_site.py --undo`
2. Run the generators, then `python3 tools/bust.py`
3. `python3 tools/light_site.py`

`tools/light_images.py` makes light copies for new product pictures. Look at each new picture before keeping it. Do not remake the existing ones with it: many had their edges repaired by hand.

To take the light look off the site for good, revert the merge.
