# Guided intake

Keep at most one question pending. Prefer the host's input card that pauses execution until the user answers, such as Codex `request_user_input` in a mode that exposes it. Use an asynchronous form, such as `request_user_input_async`, only when the current turn can stay open and receive the user's answer. A successful call to open an asynchronous card means only that it was shown. Keep the turn open and wait for the actual reply before sending a final response, advancing to the next card, or using a default. In Codex, when an interruptible wait such as `clock.sleep` is available, wait for input in intervals of at most 60 seconds. An elapsed interval alone is not an answer or a reason to close the card. Resume immediately when the user answers in the card or in chat.

If the host cannot keep a card open, reports that it expired, or the user says it disappeared, ask the same question in the normal chat with the same choices and accept the reply there. Keep any previous answers and the current project step. If the user explicitly cancels the question or task, respect that cancellation. An empty response supplies no new information.

## Card 1 · Style

For a new booklet with no style already supplied, show this as the first card:

> 请选择歌词绘本风格

Use these approved Chinese option names and descriptions verbatim.

- **复古绘本风**
  细腻水彩，色彩浓郁，营造温暖的童谣绘本氛围，打印耗墨较多。
- **丝网印刷风**
  柔和复古配色，细密网点与颗粒质感，以打印纸原色留白，家用打印更省墨。

Use the host’s distinct option title and description fields when available. For a card that only accepts option strings, display **【复古绘本风】** and **【丝网印刷风】** as the option titles, each followed by a line break and its approved description. Use the same bracketed titles when asking in chat. Accept titles with or without brackets and map **复古绘本风** to `vintage` and **丝网印刷风** to `modern-v1`. Accept earlier choices **复古版** and **省墨版** as aliases for these same presets. Both answers lead directly to the song step. Accept an explicit style selection made in conversation and skip this card when the project already has a style. If the user delegates the choice, use Vintage. Continue with the next missing input when the user has already supplied the title or lyrics.

## 第 2 张 · 歌名

> 请填写你想要制作的歌名
>
> 如果有喜欢的演唱版本、歌手或电影出处，也可以一起填写。
> 例如 Jingle Bells、Jingle Bells — Super Simple Songs、Reflection — From Mulan。

使用自由输入。把明确的版本、歌手或出处与歌名分开记录。收到歌名直接进入歌词步骤，已收到歌词则直接分页。没有版本确认卡或强制署名栏。

## 第 3 张 · 歌词

> 请粘贴你想要制作的歌词
>
> 每句单独一行，段落之间空一行，方便自动分页。可以提供完整歌词，也可以只选择喜欢的片段。
>
> 如果知道歌手、词曲作者或歌曲出处，也可以一并附上，非必填。

用多行输入，聊天或附件等效。用户说「稍后贴」「还有下一段」则等其发完。已有短歌词按所给范围制作，保留所有重复，不自行续写、补齐、校改或从网络换版本。若分行丢失，能判断时按自然语句分行并在预览时说明。只在影响含义且无法判断时请用户指明断句，无需重贴全文。

区分歌曲来源 From、演唱 Performed by、作曲 Music by、作词 Lyrics by、制作 Produced by。不得从同名作品、歌词相似度或演唱者推断制作人。只有用户明确要求时检索其指定范围，优先可靠的作品或录音署名，版本无法确定则留空，必要时仅问一个区分版本的问题。保持用户粘贴歌词为排版依据。出处适合作为副标题，歌手或版本可放在副标题或封底，避免重复。封底有可靠创作者信息时排入署名，只有版本时可排一行，没有则以插画收尾，不留署名占位。

## 第 4 张 · 插画

先展示简短的分页结果。例「共 6 段 45 行，6 页歌词，封面、封底各 1 页，无空白页。全书 8 页 A5，用 2 张 A4 纸。」如果已有明确选择，直接执行并跳过此卡。

> 请选择插画创作方式
>
> **【AI 自由创作】推荐**  
> 根据歌词自动构思全书画面。可以提供一张或几张人物、场景参考图，也可以不提供任何图片。
>
> **【自选画面参考】**  
> 根据逐页配图建议，自行寻找喜欢的参考图片，上传后由 AI 统一绘制成所选风格。

- **自由创作**。用户说直接生图、不提供图片、开始创作、自由发挥，立即按歌词创作。已有全书人物或场景参考时直接提取设定，按用户偏好延展。用户只选了自由创作且没有说明是否上传时，接一句「可以上传喜欢的人物或场景参考图，一张也可以。如果没有参考图，直接回复『开始创作』即可。」用聊天接收，不再增设选择卡。没有逐页找图任务。
- **自选画面**。用户要求找图清单或明确逐页配图时，展示下表。可接收文件夹、压缩包或分批发送，按用户指定、文件名、画面和顺序匹配，编号可选。用户还在发送就保留已接收部分。收到整批或用户表示发完后，未指定页面按已有设定补画，无需凑数。若用户明确限定只用指定画面或缺图会改变关键关系，集中说明受影响页并处理其余页面。
- 两种方式可混用。用户已同时给出风格、歌名、歌词、参考图用途或直接生图指示时，一次完成规划和创作，直接进入预览。只有图时根据上下文区分全书参考与逐页指定，确有实质歧义才询问。

表前写「下表只是建议找图方向，你可以自由选择想用的图片。我会根据你上传的图片调整配图位置和排版。」列名为「书页｜页面内容｜对应段落｜建议找图方向｜图片编号／复用来源」。每个 A5 实体页单列，连续编号，包含封面封底，行数等于总页数。页面内容写清「内页 01」等实际页码。标明原段序、拆段行号、合排段落、复用或 AI 补画。区分「小插画与歌词留白页」「纯插画页」「整页留白，无需配图」。建议图数单独说明，不要求逐页上传。

## 预览确认

预览 PDF 和可用的缩略图先展示，再发卡。预览按「封面、内页 01、内页 02、…、封底」标识。反馈中的「第 4 页」优先指内页 04，「PDF 第 4 页」指含封面的物理书页 04。用户提到的歌词或截图优先用来定位。

> 绘本已完成，请查看全书预览
>
> **【确认定稿】**  
> 生成正式 A4 打印版和阅读版。
>
> **【局部调整】**  
> 修改部分页面的插画、歌词位置、字体或其他细节。

接受自然语言确认或修改。选局部调整但未说明内容时提示「告诉我想改的页面和内容就好，例如『内页 04 的歌词往下移一点』。」已经给出修改要求则直接修改再展示。只把对当前预览的明确同意视作定稿，等待超时、普通续作、卡片已显示、带修改条件的答复都不计为确认。恢复待确认的任务时展示已保存的最新预览。
