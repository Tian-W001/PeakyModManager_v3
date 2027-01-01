---
name: Update Characters
description: 在 PeakyModManager 中新增或补全角色资料与资源（官方中英文名、昵称、角色立绘、头像、时装名称与图标），并建立对应分支、GitHub TODO Issue 和 Draft PR。Use when asked to add/update a ZZZ character, character info, avatars, character images, outfits, or outfit icons.
---

# 更新角色

在 PeakyModManager 中新增角色或补全已有角色资料。一次找不到全部信息是正常的：**找到多少就改多少**，未完成项记录在 GitHub TODO Issue 中，不要编造数据或图片。

## 输入

- 必需：角色 ID（`id`），例如 `Cissia`、`StarlightBilly`。ID 是文件名、生成代码和分支的基础，保持用户给出的拼写和大小写，不要自行改名。
- 可选：用户直接提供的全名、昵称、图片或时装信息。优先采用用户提供的内容，不要用搜索结果覆盖。

## 仓库约定

| 内容 | 位置 / 规则 |
| --- | --- |
| 角色资料源 | `scripts/characters.json`（唯一需要手改的资料文件） |
| 生成文件 | `src/shared/character.ts`、`src/shared/characterOutfits.ts`、`src/renderer/src/i18n/locales/en.json`、`zh.json`。只通过 `npm run gen:characters` 更新，不要手改生成区 |
| 角色立绘 | `src/renderer/src/assets/character_images/<ID>.png`，PNG，160×60 |
| 角色头像 | `src/renderer/src/assets/avatars/character_avatars/<ID>.webp`，WebP，200×200 |
| 时装图标 | `src/renderer/src/assets/outfit_icons/<ID>-<n>.webp`，WebP，250×270；`n` 从 `1` 开始，对应 `outfits[n - 1]` |
| 图片统一处理 | `npm run resize:images`（处理角色立绘宽度裁剪和时装图标缩放，不处理头像） |

`outfits[0]` 是默认时装，对应 `outfitId: 1`。时装 ID 由数组下标决定：**已有角色的时装只能追加、改名，不能删除、重排或插入到中间**。

## 流程

### 1. 准备工作分支和 GitHub TODO

先检查工作区，不能覆盖用户未提交的改动：

```powershell
git status --short --branch
git fetch origin
```

- 统一从最新 `origin/main` 创建 `update-characters/<character-slug>`，不再按更新内容拆小分支。
- slug 使用小写 kebab-case，例如 `Cissia` → `cissia`，`StarlightBilly` → `starlight-billy`。

```powershell
git switch -c update-characters/<character-slug> origin/main
```

若工作区不干净，先停下并询问用户，或使用独立 worktree；不要 stash/丢弃用户改动。

在仓库根目录创建 GitHub TODO Issue（本流程中的 TODO 即带 checklist 的 Issue）。先确保有角色更新专用标签，再带上 `character` 标签创建 Issue，避免与普通功能/问题 Issue 混在一起。把下方模板保存到仓库外的临时文件（例如 `$env:TEMP\character-todo.md`），再执行：

```powershell
gh label create character --color 0E8A16 --description "Character metadata and asset updates" --force
gh issue create --title "Update character: <ID>" --label character --body-file "$env:TEMP\character-todo.md"
```

Issue 模板：

```markdown
Character ID: `<ID>`

- [ ] Fullname (en/zh)
- [ ] Nickname (en/zh)
- [ ] Character image
- [ ] Avatar
- [ ] Outfit count: <N>
- [ ] Outfit names (en/zh) (placeholder): ...
- [ ] Outfit icons

Notes / sources:
- 
```

已经由用户提供并完成的项目可以直接勾选；其余保持未勾选。

- 图片不能只写路径，也不要内嵌图片：资产提交并推送到角色分支后，在 Issue 中用 Markdown 链接指向固定 commit SHA 的 GitHub 文件页（避免分支删除后链接失效）：
  - `- [x] Character image: [<ID>.png](https://github.com/<owner>/<repo>/blob/<commit-sha>/src/renderer/src/assets/character_images/<ID>.png)`
  - `- [x] Outfit icons: [<ID>-1.webp](https://github.com/<owner>/<repo>/blob/<commit-sha>/src/renderer/src/assets/outfit_icons/<ID>-1.webp)`
- 当有多个 outfits 时，`Outfit names` 和 `Outfit icons` 的每一项都要各占一行子列表并带独立 checkbox（`[x]` 表示该套名称/图标已找到，`[ ]` 表示缺失或仍是占位名），不要写在同一行；父项只要还有未完成项就保持 `[ ]`，全部完成才 `[x]`。只有一个 outfit 时才写在主项同一行。多套时装/图标格式示例：

```markdown
- [ ] Outfit names (en/zh) (placeholder):
  - [ ] Default Outfit / 默认时装 (placeholder)
  - [x] Tidestained Melody / 汐色澜音
- [ ] Outfit icons:
  - [x] [<ID>-1.webp](https://github.com/<owner>/<repo>/blob/<commit-sha>/src/renderer/src/assets/outfit_icons/<ID>-1.webp)
  - [ ] `<ID>-2.webp` (missing)
```

- 缺失的图片（包括头像和额外时装图标）保持未勾选，不要放占位图。
- 使用 `Default Outfit` / `默认时装` 或 `Outfit 1` / `时装 1` 等占位时装名时，保留 `(placeholder)` 且不要勾选该项；找到真实名称后替换并勾选。
- 全部完成后在 `Notes / sources` 只补一行 `- Draft PR: #<number>`；来源和缺失项说明放在 PR 描述中，不要写进 Issue 正文。

### 2. 查找角色资料

按信息类型查找，记录来源链接，找不到就留到 Issue 中：

1. **官方全名（en/zh）**：**严格以官网为准**
   - 英文：<https://zenless.hoyoverse.com/en-us/main>
   - 中文：<https://zzz.mihoyo.com/main?utm_source=oolandingpage>
   - 对应语言只采用对应官网页面/官方公告中的写法；官网为动态页面时，可使用浏览器或网页搜索定位官方页面，但不要用 Fandom、wiki、社区译名或自行翻译替代官方全名。
   - 官网确实找不到时不要编造：对应字段暂用角色 ID 占位，并在 Issue 中标记为待补全。
2. **昵称（en/zh）**：
   - 用户指定则直接使用。
   - 否则搜索社区常用简称，通常是名字（first name）；中文取常用中文简称。不要与已有角色重名到无法区分；有歧义时采用更常见的官方/社区称呼并记录来源。
3. **角色立绘**：从官网角色页/素材中获取，直接保存为 `<ID>.png`。
   - 官方图大概率是 161×60，`npm run resize:images` 会自动裁成标准的 160×60；不要手动预裁剪。
   - 如果尺寸/格式明显异常，再先处理成可识别的 PNG，并在验证时确认最终为 160×60。
4. **角色头像**：查 Fandom 分类 <https://zenless-zone-zero.fandom.com/wiki/Category:Agent_Avatars>。
   - 目标为 200×200 WebP。
   - 该图片经常缺失，或由用户手动提供；找不到时不要用其他图片冒充，保持 Issue 未完成并请用户补充，界面会回退到 `Unknown.webp`。
5. **时装名称与数量**：
   - 优先从官网、游戏内公告或 wiki 查时装列表及中英文名。
   - **时装数量大概率查不到：查不到时只写一套默认时装，不要生成 `Outfit 1` 等占位条目。**
   - **默认时装最终也有名称**；查不到时先用占位名 `Default Outfit` / `默认时装`，但**默认时装占位名算缺失项**，Issue/PR 中不能勾选完成，后续找到真实名称后要替换。
   - 只有确认存在额外时装时才追加到数组末尾；额外时装名称未知时再使用占位名 `Outfit 1` / `时装 1`、`Outfit 2` / `时装 2`，同样算缺失项：

     | `outfits` 下标 / `outfitId` | 英文占位名 | 中文占位名 |
     | --- | --- | --- |
     | `0` / `1`（默认时装） | `Default Outfit` | `默认时装` |
     | `1` / `2`（仅确认存在时） | `Outfit 1` | `时装 1` |
     | `2` / `3`（仅确认存在时） | `Outfit 2` | `时装 2` |
6. **时装图标**：查 Fandom 分类 <https://zenless-zone-zero.fandom.com/wiki/Category:Agent_Icons>。
   - 默认时装图标通常为 `File:Agent XXX Icon.png`；通常只需要下载默认时装图标 `File:Agent XXX Icon.png`。
   - 只有已确认并追加额外时装的，才继续找对应 `File:Outfit XXX Icon.png`；没有对应 `outfits` 条目的图标不要加入。
   - 下载/获取原图后，按目标时装 ID 重命名源文件：`<ID>-1.png` 对应默认时装，`<ID>-2.png` 对应第二套，以此类推；源文件放在 `src/renderer/src/assets/outfit_icons/` 下。
   - 运行 `npm run resize:images` 会生成同名 `.webp`（250×270，透明补边）。脚本不会删除源 PNG/JPG；转换成功后删除源文件，目录中只保留 `.webp`。
   - 找不到某套图标时保持 Issue 未完成，缺失图标会回退到 `Unknown.webp`。

对于无法确认的名称字段，不要留空字符串或臆造翻译：全名缺失时用角色 ID 占位，其他名称缺失时可用已确认名称或角色 ID 占位，并在 Issue 中标记为待补全。凡使用 `Default Outfit` / `默认时装`、`Outfit 1` / `时装 1` 等占位名的时装都算名称缺失，不能勾选完成。

### 3. 更新 `scripts/characters.json`

- 新角色追加到数组末尾，保持已有角色顺序。
- 已有角色只修改本次涉及的字段，不要改动无关角色。
- 使用标准结构（UTF-8，2 空格缩进）：

```json
{
  "id": "<ID>",
  "nicknames": {
    "en": "...",
    "zh": "..."
  },
  "fullnames": {
    "en": "...",
    "zh": "..."
  },
  "outfits": [
    {
      "en": "Default Outfit",
      "zh": "默认时装"
    }
  ]
}
```

### 4. 生成与处理图片

```powershell
npm run gen:characters
npm run resize:images
```

- `gen:characters` 必须运行，并提交生成的角色列表、时装数量和中英文 i18n 改动。
- 新增角色立绘/图标时必须运行 `resize:images`。
- 若只改头像，仍检查头像是否为 200×200 WebP；`resize:images` 不会转换头像。

### 5. 验证

```powershell
npm run typecheck
npx vitest run tests/outfits.test.ts
git diff --check
git status --short
```

检查：

- `characters.json`、生成文件和资源文件都在本次改动中。
- `character_images/<ID>.png`（若已找到）是 160×60 PNG。
- `avatars/character_avatars/<ID>.webp`（若已找到/提供）是 200×200 WebP。
- 已找到的 `outfit_icons/<ID>-<n>.webp` 都是 250×270 WebP，且 `n` 不超过 `outfits` 数量；没有对应时装的图标；没有残留临时源图。
- 文件名大小写与角色 ID 完全一致（Windows 不区分大小写，但 Linux/CI 区分）。
- 没有手改 `AUTO-GENERATED` 区，也没有提交临时文件。

如代码生成或类型检查出现新错误，先修复再提交。

### 6. 提交、推送并创建 Draft PR

```powershell
git add scripts/characters.json src/shared src/renderer/src/i18n src/renderer/src/assets
git commit -m "Add <ID> character"
git push -u origin update-characters/<character-slug>
```

仅在确认 `git status` 后 `git add`，不要误加临时文件。已有角色更新可使用 `Update <ID> character info` 等更准确的提交信息。

创建 Draft PR。把下方模板保存到仓库外的临时文件（例如 `$env:TEMP\character-pr.md`），再执行：

```powershell
gh pr create --draft --base main --label character --head update-characters/<character-slug> `
  --title "Add <ID> character" --body-file "$env:TEMP\character-pr.md"
```

PR 模板（只列出本次放了什么，不要写 Summary/Sources/TODO 等项目）：

```markdown
- Add/update `<ID>` metadata in `scripts/characters.json`.
- Add `character_images/<ID>.png`.
- Add `outfit_icons/<ID>-1.webp`.
- Regenerate character list, outfit counts, and i18n files.
```

- 按实际提交内容增删条目；不要写 Sources、TODO、缺失项说明或 `Refs`/`Closes`。Issue 的 `Notes / sources` 中保留 Draft PR 链接即可。
- 结束时只把 Issue checklist 更新为实际完成状态，并保留 Draft PR 链接。
- 保持 Draft 状态，不要自行标记 Ready、合并或关闭 Issue，除非用户明确要求。
- 用户后续补充缺失信息时，在同一个分支和 PR 上继续修改、重新验证并更新 Issue checklist。
