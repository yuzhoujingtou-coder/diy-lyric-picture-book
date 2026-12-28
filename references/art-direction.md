# Art direction

## 全书创作

先在逐页计划中记录主角外形、人数、衣着、比例、相互关系，地点与季节，主色和点缀色，笔触、纸纹、情绪和贯穿的小道具。让场景按歌词发展，重复副歌可换动作、时间、视角或取景距离。让封底呼应一个已经出现的细节。

- 零图时从歌词建立一套原创角色和场景。单张角色图用于保持人物特征，单张场景图用于保持环境特征。除非用户指定，允许变化姿势、动作和视角。
- 多图时给每张图标记用途，例如全书人物、场景、风格或指定页面。明示的逐页参考应保留关键朝向、动作和人物关系。用户指定的画面优先于建议情节。
- 内部先做一张能体现主角、场景、配色和文字空间的代表页。沿用已有合格样张，核对后让后续页面参考它。每页检查身份特征、主体数量、动作关系、构图变化、预留文字和页码空间，必要时针对该页调整。无需弹出样张确认卡。
- 生成前按实际文字估算位置与高度，并留出图文间距。页脚底部约 16 mm 在页码所在区域保持安静。缩略图检查整体节奏，大图检查形体、笔触和清晰度。

## 复古绘本风 / Vintage (default)

Use the visual language of richly painted American nursery-rhyme books: fine irregular pen or dark umber ink contours, hand-painted detail and translucent watercolor layers with visible pigment. Concentrate detail in faces, cloth, wood, foliage and foreground objects. Paint quieter areas with a pale wash or leave paper visible. Warm ochre, brick red, forest green, deep blue and muted plum are starting colors. Choose colors that suit each song. Use soft paper grain. Keep the richness of the color and small hand-drawn details.

### Cover and page rhythm

- Reserve the top of every Vintage front cover for the standard title scroll. Use a single broad cream parchment ribbon with a gently arched face, curled-under ends, fine ink outlines and warm ochre shading. Keep the central face pale and blank for the title and optional subtitle. Put the scene and its main subjects below the scroll. If the generated scroll is missing, too narrow, or too shallow for the title, edit the cover art to make room.
- Typeset the title and optional subtitle as separate, selectable text inside the parchment face. Use Berkshire Swash by default, with a smaller subtitle in the same typeface. Set the title box from the actual illustration. Check that each line clears the upper and lower curves and the rolled ends. Use the verified cover in the reading PDF, print PDF and any requested standalone front cover.
- Paint several interior pages as complete scenes. For each lyric block use a natural quiet area—sky, wall, snow, water or surrounding paper. Vary its placement between pages. Keep dark lettering on pale areas or use pale type on a reliably dark and quiet area. Check the actual illustration before fixing a position.
- Across the book, use **one or two spot-illustration pages** for contrast. Scale this to the length of the book, using at most one in a two-interior miniature. Choose two or three meaningful pieces from a recurring story motif or a user image and redraw them as separate groups on warm white paper. Keep connected subjects or an essential interaction together. Separate supporting motifs, like a pair of lanterns or a small reflection. Leave coherent open areas for complete lyric phrases. Give text ample vertical separation from the previous foreground edge.
- Use Gill Sans when available. Use the included Cabin as the portable humanist alternative. Emphasize only the first letter of the first sung stanza in the entire book, at 1.35 times the local body size with a slightly heavier weight. Use a raised initial on the normal baseline, never a multi-line drop cap. Keep original case and punctuation. Leave opening quotes and singer labels at their regular sizes. Do not repeat the treatment after line wraps, page breaks, block changes or new stanzas. Page numbers sit at bottom center between two small waves.
- A quiet small illustration or group of vignettes works on the back cover. Add credits below the art when the user provides them.

### Prompt construction

Use the visual plan and any assigned source images for the traits or actions they control. Use an approved painting or supplied references for the ink-and-wash language and how text is accommodated. Describe the image group, what may be simplified, dominant pigments, paper and the exact intended text areas as approximate percentages from the top left. Requests should specify no invented letters or numbers, a portrait page-like frame, and the right scene or spot-illustration mode. Apply the same style description to each portion of the book.

## 丝网印刷风 / Modern V1 (ink-conscious)

Use the look of Japanese independent-book Risograph printing for the illustrations: a few restrained muted inks, controlled color blocks, fine halftones in selected areas and subtle paper or registration texture. Keep printed areas small and background coverage light on the physical **page**. White paper provides the ground around the art. Use a limited number of color accents, preserve readable dark text and keep the default illustration area around one third to two fifths of the page. Use a slightly larger area when it materially improves the picture, and retain the white borders and clean outer corners. Covers use inset illustrations too. Use the original [Risograph Screen Print Picturebook skill](https://github.com/bonniechantt/risograph-screenprint-picturebook) by bonniechantt if available. The package also includes art direction for use with an integrated image editor.

Use Berkshire Swash for title and subtitle. Use Baskerville for text and numbers, with Libre Baskerville included as a fallback. Keep the familiar crisp irregular artwork edge from the modern proof. Ask for an isolated, organically shaped field, transparent outside. Use the supplied shape as a guide. Use small paired rules beside outer-corner folios, mirrored on left and right.

## Across both families

Keep the uploaded image's meaningful direction and character relationships. Generate text-free art and supply lyrics and titles as exact, selectable text during layout. Choose one approved art sample as a style anchor when consistency matters. Ask for targeted changes to only the image that fails inspection. Use the user's own reference images and typography preferences as the primary guide for the new book.

## When image review blocks a page

1. If a tool reports a copyright-related rejection or a moderation block, mark the affected page and keep the reason exactly as specific as the tool provides. For a generic moderation result, say the tool blocked the illustration and did not disclose a specific reason. Identify a copyright reason only if the tool actually reports it. Do not retry the rejected request through a different prompt, model, or tool to bypass review.
2. Group affected page numbers or filenames in one concise request. For selected references ask for replacements only for those references. For original art without reference files ask for an alternative scene idea only for the affected pages. The user chooses the new images. Keep the accepted artwork, lyrics, pagination, and style from this project. Continue any pages that can be processed independently, and handle each replacement through the same art and inspection workflow when it arrives.
3. Use only successfully processed artwork in layouts, including working proofs and covers. Do not substitute unprocessed uploads for blocked or missing artwork. You may share completed standalone samples while waiting. Export the complete reading-order and print files only when every planned illustration is ready.
