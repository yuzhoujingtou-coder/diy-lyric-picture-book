# Print layout and image placement

The renderer uses Python 3.9+ and ReportLab. Run from a workspace where the lyrics and selected artwork are readable. Use the bundled requirements at setup if ReportLab is missing. All paths in the manifest resolve relative to the manifest file, so the working project remains portable.

## 分页和印张

从 Skill 目录调用脚本，项目文件使用实际路径。按 UTF-8 保存原文，排版源每个演唱行独占一行，段间空行，行号不计空行。明确的演唱提示单列，用 label 关联实际歌词块。

```sh
python3 scripts/songbook.py measure path/to/lyrics.txt --style vintage
```

measure 默认用 110 mm 宽的文字区，复古高度 52 mm，丝网印刷 modern-v1 高度 78 mm。用 --width-mm、--height-mm、--size-pt、--leading-pt、--body-font 试算真实可用空间。默认按各行折行数、段距、断句、孤行及补白数量比较不同分法。capacity_estimate_ranges 是建议的一起排版的原文行号。文本测量无法判断旋律和完整语义，助手结合歌词调整断点，回查每页真实高度与行距。若明确设置的文字框太小，先扩大安静区域。

优先一段一页。相邻短段合排保留段间距，长段按完整乐句拆开。不为凑页数重复歌词、挤行距、缩小字号或拆散短句。歌词内页常见为 2、6、10、14 页，加封面封底正好用 1、2、3、4 张 A4。只有一个乐句或若干行语义不可拆时，可用一页歌词和一页相关的无字叙事插画，后者写成 {"art_only": true, "image": "art/scene.png"}，列入计划并计入内页，勿复制歌词。单行测算中 suggested_art_only_leaves 会提示这一页。短歌若已有自然分句，优先分成两页歌词。

仅当自然分法仍无法兼顾可读性时才补必要的空白页，最多三页。程序在封底前自动补足 A5 总页数至 4 的倍数。有指定位置时才显式加入 {"blank": true}，空白页不放歌词、图或页码。计算全书时包括两张封页、所有内页及补白。A4 实际张数是总页数除以四，打印面数是总页数除以二。若计划因实际构图变化，更新统计和对应关系。

## 复古绘本开篇首字

`vintage` 在测量、预览和拼版时自动识别第一段歌词的首个字母（中文取首字），跳过标签、空格和标点，保留原文大小写。全书仅此一处按所在歌词框正文字号的 1.35 倍排印，与同行共用基线，不下沉。Gill Sans 优先使用半粗体，缺少对应字重时用同色细描边略微加粗。旧稿中的 `initial` 开关在复古风中不再控制首字。丝网印刷风保留原有设置。

为放大后的字形预留宽度和顶部净空，特别检查上方的演唱者标签与插画。空间不足时调整文字框或分页。旧版复古绘本如需重新导出，先重新预览并取得确认。

## Text and illustration spacing

- Reserve room for the full lyric block or credits and their surrounding clear space when planning the artwork. For text next to a distinct scene, vignette, or subject, use a 10 mm clear gap as the A5 layout default. Aim for 12–15 mm at edges with dense detail or strong contrast.
- Inspect each rendered A5 page at actual size before exporting the two delivery files. Judge from the nearest visible letter to the nearest distinct contour or dense patch of illustration. Treat even paper grain or a quiet watercolor wash as background. Full-bleed image bounds include those quiet areas, so the PDF image rectangle is unsuitable for measuring this gap. Check the space next to the text on all sides, including on the back cover.
- If the gap feels cramped, first move the text within the print-safe area. If it runs into the folio or margin, move or reduce the artwork, or make more room in the composition. Keep the approved type size, leading, and lyric content whenever the layout allows. Re-render the changed page. Check its A4 imposition after confirmation. For a title inside a scroll, judge the padding from the letters to the parchment curves and rolled ends.

## Manifest

All sizes use millimeters except point sizes (suffix `_pt`). A rectangle is `[left, top, width, height]` measured from the artwork or page's **top left**, with x to the right and y downward. A line range is a one-based inclusive pair. All blocks, in reading order, must cover every sung line exactly once. Empty spaces and decorative folios do not count as lyrics. Assign blocks based on the design and specify a dark or light text color only when the artwork needs it.

```json
{
  "title": "Paper Lanterns",
  "subtitle": "A home song",
  "style": "vintage",
  "lyrics": "lyrics.txt",
  "cover": {
    "image": "art/cover.png",
    "title_box_mm": [20, 9, 108.5, 26]
  },
  "pages": [
    {
      "image": "art/01.png",
      "blocks": [
        {"lines": [1, 4], "box_mm": [62, 28, 76, 40], "align": "center"}
      ]
    },
    {
      "image": {"path": "art/02.png", "fit": "contain", "box_mm": [8, 8, 132.5, 194]},
      "folio_ink": "#302820",
      "blocks": [
        {"lines": [5, 8], "box_mm": [15, 20, 104, 38]},
        {"lines": [9, 12], "box_mm": [54, 145, 84, 36], "label": "Both"}
      ]
    }
  ],
  "back": {
    "image": "art/back.png",
    "credit_lines": ["Written and illustrated for this sample"],
    "credit_box_mm": [16, 176, 116, 20]
  }
}
```

An image may be a path (use the selected style's default placement), or an object with `path`, `box_mm`, `fit` (`contain` or `cover`) and optional `crop`. A `crop` is the explicit proportional rectangle `[left, top, width, height]` within the source (values between 0 and 1). Use it only on inspected art. `cover` fills the box with proportional edge cropping and `contain` fits the whole selected region. Modern page images default to inset placement on plain white paper, above or below text boxes depending on actual available space. Explicit boxes support individualized layouts. Keep Modern image boxes separate from text boxes. Aim to use no more than about 40% of the page for an illustration box.

Optional manifest keys include `body_size_pt`, `leading_pt`, `title_size_pt`, and `fonts` (keys `body`, `cover`, `folio`). Use a relative TrueType path for each value or an object with `path` and zero-based TTC `index`. Use the same cover typeface for title and subtitle. Each text block may set `size_pt`, `leading_pt`, `ink`, `label` and `align` (`left` or `center`). Labels identify singers or sections and are omitted by default. For mixed lyrics, e.g. a duet with a one-line solo, split the ranges or add a short cue beside the affected line while keeping the source order. Include inspected images on both covers and on every illustrated leaf. Omit credit_lines and subtitle when the corresponding information is absent. For credit-free backs, compose the closing illustration across the available space.

Use enough safe padding for normal home printers. The renderer protects text boxes within the safe area, reports text overflow, and pads the booklet as needed. Review every final leaf because image content and visual placement depend on the actual artwork. Full-page Vintage art can meet the trim. A printer with standard margins may leave a white border at actual size. Text and meaningful subjects should remain comfortably inside. The file is sized for a folded home-print booklet.

## 字体与全书预览

程序分别检查标题和副标题、正文及署名、页码。首选字体缺字时尝试本机可用的兼容中文 TrueType 字体。必要时在 fonts 中明确指定有嵌入许可且覆盖所需字符的字体路径和 TTC index，测量和预览保持一致。--portable-fonts 仅使用包内字体和显式指定的字体。无法显示的字不得删除或替换，先处理字体问题。不要把本机字体加入分享包。

用独立的版本目录保留历次预览，例如 review/v01、review/v02。先执行 preview，仅生成一份可放大的阅读顺序预览 PDF，书签按封面、内页编号、封底标注。用户看到的 PDF 必须和后续验证所用文件相同。可用宿主 PDF 工具渲染缩略图，或在有 PyMuPDF 和 Pillow 时运行 overview.py。缩略图上的标记位于书页外。

```sh
python3 scripts/songbook.py preview path/to/manifest.json --out-dir path/to/review/v01
python3 scripts/overview.py "path/to/review/v01/Paper Lanterns-预览版.pdf"
```

提交给用户前，核对每行歌词与原文、重复次数、标点、所有演唱提示和总页数。逐页检查实际字形与画面间距、明暗对比、页码、卷轴内边距和封底。未通过则先修正并重新预览。用户确认之前不执行 render。局部调整时复用旧稿通过的插图，保存修订后的预览供确认。

## 确认后的导出

用户明确确认当前预览后，传入其实际路径，仅为当前确认的版本执行下列操作。使用同一环境、字体、选项、源文件和插画。脚本重新生成阅读页，按 SHA-256 核对其与确认稿一致，差异会阻止导出。文件比对只验证版本一致，用户确认由助手在对话中取得并记录。

```sh
python3 scripts/songbook.py render path/to/manifest.json --approved-preview "path/to/review/v01/Paper Lanterns-预览版.pdf" --out-dir "path/to/outputs/Paper Lanterns"
```

默认只生成「歌名-A4打印版.pdf」「歌名-阅读版.pdf」。文件名不安全字符替换成短横线，原书名照排。工作目录与交付目录分开，重名的不同版本用独立目录保留。仅在明确要求独立封页时使用 --covers。阅读版每页 148.5 × 210 mm，打印版 297 × 210 mm。按折叠顺序复核 A4 左右半页与对应阅读页的文本和插图，含每次重复、页码、封面封底和必要补白。确认没有溢出、缺图或误裁。八页样例依次是 8/1、2/7、6/3、4/5。A4 横向 100% 双面短边翻转，已拼版，不再套用小册子模式。
