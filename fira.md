# Fira Code text for Kreative Square

## Implemented build

The shipped regular font uses a 419-unit base advance and an ASCII-only horizontal `kern` table. The original SM files remain unchanged. Keep the CSS name `KreativeSquare`. The internal family is `Kreative Square Text` to avoid collisions with installed copies of the original. The grid companion carries the same pair adjustments. The terminal applies them only to text that fits its assigned columns.

The editor centers individual glyphs and measures U+2588 for its square tiles. The terminal measures W for layout and rasterization, so its map uses `KreativeSquareGrid, KreativeSquare`. The first face is an ASCII-only subset with identical outlines shifted 150 units to center them in a 720-unit advance. All other characters fall through to the main font.

To reproduce the webclient files exactly, use the original regular TTF from open-relay `33802eec` as `original.ttf` and build `Medium.ttf` as described below. From a scratch directory with those inputs, run the following commands.

~~~bash
python ~/open-relay/KreativeSquare/fira.py original.ttf Medium.ttf KreativeSquare.ttf
python ~/open-relay/KreativeSquare/fira.py original.ttf Medium.ttf KreativeSquareGrid.ttf --mode grid
~~~

Use `--mode reading` with a separate output file to compare B. For a fresh SFD build, run `FIRA_MEDIUM=/absolute/path/to/Medium.ttf bash build.sh` in a copy of `KreativeSquare/`. Omitting the variable builds the original design. The SFD timestamp patch redraws U+F800 with the current date. The deployed build used the original TTF to preserve even this glyph. Generate the grid companion separately for the webclient.

Both build paths passed the protected-glyph comparison against their own controls. The deployed font preserved 6,232 non-ASCII and unencoded slots, all cmap and GSUB data and PUAA. HarfBuzz checked all 9,025 ASCII pairs on each face with kerning enabled and disabled. Chromium rendered the map in both DOM and WebGL modes with a simulated connection.

## 1. Lock the character set

Interpret “regular keyboard” as printable US keyboard ASCII. Use an explicit allowlist of Unicode code points, never a glyph-name pattern or a Unicode category.

| Code points | Contents | Count |
| --- | --- | ---: |
| U+0020 | Ordinary space, advance only | 1 |
| U+0021–002F | `! " # $ % & ' ( ) * + , - . /` | 15 |
| U+0030–0039 | 0–9 | 10 |
| U+003A–0040 | `: ; < = > ? @` | 7 |
| U+0041–005A | A–Z | 26 |
| U+005B–0060 | Left bracket, backslash, right bracket, caret, underscore, grave accent | 6 |
| U+0061–007A | a–z | 26 |
| U+007B–007E | Left brace, vertical bar, right brace, tilde | 4 |

Assert that the set equals `set(range(0x20, 0x7F))`. Replace 94 visible outlines and adjust the blank space so words do not retain a square gap. Leave everything else alone, including nonbreaking space, accented letters, other scripts, curly quotes, mathematical minus, arrows, box drawing, blocks, private-use art, controls and unencoded glyphs. Do not add Fira Code ligatures, alternates, mappings or features.

## 2. Reproduce the control and donor

The review used open-relay `33802eec`, openrelay-tools `47d80f88` and Fira Code `5374c782`. Record full revisions, local changes, input hashes and tool versions with future previews. Use disposable copies throughout. The target script cleans its output directory and fontmake creates intermediates.

1. Copy `KreativeSquare/`, `features/` and the populated `openrelay-tools/` submodule into a temporary directory as siblings. Copy `~/FiraCode` there as `donor/`. Leave the tracked sources, shipped files and original donor untouched.
2. Build the regular and SM controls with FontForge, fontTools, Python, ttf2eot and zip available. Run `bash build.sh` from the copied `KreativeSquare/`. The updated script imports the standard library `unicodedata` before loading the book generator so the sibling script cannot shadow it. Keep the final controls and build the candidate on the same date.
3. The donor checkout has no built TTF. In a separate environment install the tested versions below. Run from the temporary root with that environment active. This uses the donor script’s fontmake step and skips autohinting because the transplant discards donor instructions.

~~~bash
python -m pip install fontmake==3.12.2 glyphsLib==6.17.2 ufo2ft==3.11.0 fonttools==4.69.1 uharfbuzz==0.57.0
(
  set -e
  cd donor
  for weight in Medium Regular; do
    fontmake -g FiraCode.glyphs -o ttf --output-path "../$weight.ttf" -i ".* $weight"
  done
)
~~~

4. Require all 95 characters to map to distinct slots in each font. Resolve names by Unicode separately. Check every target cmap, including legacy mappings, for aliases and trace component dependencies from protected glyphs. The rebuilt regular control has 6,252 preferred mappings, no outside aliases to ASCII and no composites referencing ASCII. Repeat on new inputs and stop if a protected glyph would change. Donor dependencies are irrelevant once the selected outlines are decomposed.

## 3. Size the text and contain overhangs

Measurements below come from the rebuilt fonts. Kreative Square has 720 units per em, Fira Code 2,000. Use actual contour heights for matching. A straight em conversion would make H about 495 units tall.

| Measurement | Original | Fira Code Medium | Proposed Medium |
| --- | ---: | ---: | ---: |
| H height | 480 | 1,374 | 480 |
| H vertical stem | 80 | 232 | 81 |
| x height | 400 | 1,050 | 367 |
| ASCII advance including space | 720 | 1,200 | 419 |

Use Medium first. Its stem matches closely, while Regular’s 173-unit stem becomes about 60. Check n, 0 and mixed text beside the original symbols at reading sizes. The x-height falls about 8%. Keep lowercase and capitals at the same scale and assess that tradeoff visually.

- Multiply both axes by `480 / 1374` (about 0.34934), retain baseline zero for letters and numbers, preserve the donor’s sidebearings and round once after all transforms. The advance drops 41.8%. This measures cell width, not the visible gap in every pair.
- Treat −160 to +560 as a conservative design target for the new ink. The original parentheses reach −176 and +576, so the nominal line metrics alone do not establish clipping. Preserve ascent, descent and line gaps. Check actual rendering on adjacent lines.
- **Twelve Medium characters exceed +560.** These are dollar, both parentheses, both slashes, both square brackets, caret, grave accent, both braces and vertical bar. Try a vertical shift of `min(0, 560 − scale × yMax)` before rounding, using the same shift for matched partners. Dollar needs the largest shift, about 32 units, ending at −141 to +560. The lowest unshifted ink rounds to −150. Check delimiter alignment, dollar against digits and consistency of the slashes. If these shifts look uneven, compare a single global scale of `min(560/1695, 160/429)`, giving H about 454 and width 396. Recompute all bounds and bearings for any alternative weight or scale.
- **Medium Q needs horizontal clearance.** Its tail reaches x = 425 in a 419-unit cell and crosses into a following full block. Test a 12-unit left shift for Q only. The measured bounds become 16–413, leaving six units on the right. Verify Q next to blocks on both sides, punctuation and adjacent letters. Keep the advance fixed in preview A.
- Never stretch a glyph, individually normalize letter sizes or center every shape by its ink box. Preserve intentional punctuation offsets and round-letter overshoots.

## 4. Text kerning and earlier spacing trials

**A. Natural spacing.** Start with a fixed 419-unit ASCII advance, including space, and no pair adjustments. This preserves equal ASCII columns in ordinary text runs. Square symbols, nonbreaking spaces and precomposed accented letters retain their original widths. Both previews therefore break mixed square grids. Keep the unchanged SM edition available for those layouts.

**B. Reading variant.** If A still has conspicuous gaps, compare a second preview. Inspect i, l, period, comma and quotes first. Fira Code’s serifs may already fill some cells. Try reducing only loose advances in 5% steps up to 10% initially. For symmetric trimming, shift ink left by half the reduction. Keep intended asymmetry, check both bearings and leave digits tabular. Test ordinary space at 75–85% of A’s width (314–356 units). B sacrifices ASCII column alignment. Prefer A unless B clearly improves reading at normal sizes.

**Shipped pair adjustments.** The default build retains A’s widths and adds legacy format 0 kerning between printable ASCII glyphs. In `add_text_kerning`, the right trim of the first character and the left trim of the second combine with optical corrections for pairs such as AV, To and WW. Digits have a uniform adjustment within numeric runs. The settings use proportional sans-serif spacing as a guide while allowing for the wider Fira Code letterforms. Non-ASCII boundaries, outline data and all standalone advances remain unchanged. With kerning disabled the result is A. The optional reading preview is an earlier alternative for comparison.

The regular control has GSUB but no GPOS or legacy kern table. In a HarfBuzz test, adding a GPOS-only AV adjustment disabled fallback mark positioning. The acute in U+2605 U+0301 moved from offset (−35, 255) to (0, 0), changing protected text. **Avoid adding GPOS for this plan.** A trial legacy horizontal `kern` format 0 pair of −10 preserved the tested mark offsets and shortened AV by 10 units. This was a diagnostic value, not a recommended AV correction. Test any justified pairs with kerning enabled and disabled in each intended renderer. Some may ignore legacy kerning. Require acceptable spacing without it and drop the table if it causes regressions.

## 5. Integrate the selected preview

- Add an opt-in fontTools step after `ksquare.fea` compilation and before PUAA generation in the regular build only. Keep the SFD and SM branch independent. Require an explicit donor path for this mode. Use separate preview names and output paths to avoid cache conflicts and overwrites.
- Draw the 94 donor glyphs through a decomposing recording pen, a uniform transform and a TrueType glyph pen. Replace existing target slots, omitting stale instructions. Keep space empty. Store rounded advances and left bearings from final xMin, zero for space. Preserve glyph order, cmap, GSUB, protected glyphs and original line metrics.
- Recompute glyph bounds, head, hhea and maxp summaries. Explicitly refresh OS/2 xAvgCharWidth and sxHeight. A plain save left these at 713 and 400 in the trial. Recalculation for A yielded 708 and 367. Keep sCapHeight at 480 for A and update it if the scale changes.
- Preserve the existing PUAA, EOT, ZIP and lowercase-copy stages. Verify the archive contents and both font editions. Keep the existing Fira Code credit in `KreativeSquare/OFL.txt` and include the donor copyright and license notices in the package. Record weight, transforms, advances and any approved pairs.

## 6. Verify before release

**Initial review evidence.** A temporary pre-PUAA Medium A prototype with the shifts above preserved every protected glyph’s compiled outline data and horizontal metrics. All 9,025 ordered ASCII pairs shaped like their two isolated characters in the default HarfBuzz run. This checks substitutions and positioning consistency. It does not establish visual spacing quality. Repeat the following checks when rebuilding.

1. **Scope and packaging.** Compare against controls from the same run. Require identical cmap entries, glyph order, protected contours, components, instructions, bearings and advances, including unencoded glyphs. Confirm 94 outline changes and an empty space with the intended advance. Compare GSUB behavior, PUAA payload and line metrics. Check SM against its own control, accounting for generated timestamps and checksums.
2. **Geometry and spacing.** Report transforms, bounds and both bearings for every changed character. Shape all 9,025 pairs with kerning on and off. Compare glyph IDs, advances and offsets against the intended metrics and any approved exceptions. Check actual ink intersections separately using positioned outlines or raster masks. Examine extreme gaps and boundaries such as █Q█, Q_, Q/ and A★B. Do not reject pre-existing overlaps in protected art.
3. **Shaping regressions.** Test U+0041 U+030A U+0308 → uFF128 and C + U+200D + r → uFFC24. Confirm A + U+0301 still composes to the original Aacute. Inspect x + U+0301 visually since its base changes. Require unchanged mark placement on protected bases such as ★ and é. Exercise ss06 and ss07 separately on U+2581 and ss08 and ss09 separately on U+25B6. Compare private-use samples from `pua.html` and ensure no new coding ligatures appear.
4. **Visual review.** Render the control and both previews at 12, 16, 24 and 48 px with identical settings, default line spacing and no extra tracking. Include all 95 entries, a prose paragraph, code, stacked lines and the samples below. Check weight, baseline, gaps, clipping, connected box lines and transitions into square art.

~~~text
Hamburgefontsiv  minimum  illi  WWW  000111  O0 Il1
AVATAR  To Wa Yo  "Hello," she said.  ($123) [now] {try} /|\
if (a != b && x <= 10) { return foo_bar[i] -> y; }
█Q█  A★B  x→y  A−B  café  Δx  123│456  ┌──┬──┐  ░▒▓█
~~~

Save the specimens, metric diff and shaping report. Release only after the protected comparisons pass and the selected version reads evenly without new collisions or clipping.
