# Affiliate link swap list

Every affiliate button has `class="aff"` and `data-program="..."`. Until a program approves us, the link goes to the brand's normal homepage (earns nothing, but works).
When an approval arrives, replace the href in the `_src/` file and run `python3 -I _build.py`.

| data-program | Network | Status |
| --- | --- | --- |
| blueland | Impact | not applied |
| dropps | its partner network | not applied |
| grove | its partner network | not applied |
| etsy | Rakuten | not applied |
| thredup | its affiliate network | not applied |
| amazon | Amazon Associates | apply after ~20 articles |
