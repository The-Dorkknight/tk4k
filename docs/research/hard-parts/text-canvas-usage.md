# Which Text and Canvas features real code uses

From the 2026-11-20 static scan (apps + libraries, `docs/research/compat/`). Small sample: 31 files that create a Text, 20 that create a Canvas. **Limitation:** `insert`, `get`, `index` and `count` are not counted, because the scanner drops method names that also belong to Python's str/list/dict (they would be counted wrongly everywhere). Methods absent from the tables were not seen at all (e.g. Text `window_create`, `image_create`, `dump`, `peer_create`; Canvas `postscript`, `find_overlapping`).

### Files that create a Text: 31

| method | % of those files |
|---|---|
| `delete` | 61% |
| `mark_set` | 39% |
| `tag_add` | 35% |
| `tag_remove` | 35% |
| `bbox` | 29% |
| `see` | 29% |
| `tag_names` | 19% |
| `tag_config` | 13% |
| `search` | 13% |
| `yview` | 13% |
| `mark_names` | 13% |
| `compare` | 13% |
| `tag_nextrange` | 13% |
| `tag_configure` | 13% |
| `mark_unset` | 13% |
| `tag_raise` | 10% |
| `tag_bind` | 10% |
| `dlineinfo` | 6% |
| `tag_ranges` | 6% |
| `edit_separator` | 6% |
| `xview` | 6% |
| `tag_lower` | 3% |
| `edit_undo` | 3% |
| `edit_redo` | 3% |
| `edit_modified` | 3% |
| `edit_reset` | 3% |

### Files that create a Canvas: 20

| method | % of those files |
|---|---|
| `delete` | 70% |
| `create_text` | 45% |
| `create_window` | 45% |
| `bbox` | 40% |
| `create_image` | 35% |
| `itemconfigure` | 35% |
| `tag_bind` | 30% |
| `itemconfig` | 20% |
| `create_rectangle` | 20% |
| `create_line` | 15% |
| `yview` | 15% |
| `canvasy` | 15% |
| `lift` | 15% |
| `tag_lower` | 10% |
| `xview` | 10% |
| `create_oval` | 10% |
| `create_polygon` | 10% |
| `canvasx` | 10% |
| `coords` | 10% |
| `scale` | 5% |
| `select_from` | 5% |
| `find_withtag` | 5% |
| `create_arc` | 5% |
| `find_all` | 5% |
| `tag_raise` | 5% |
| `type` | 5% |
