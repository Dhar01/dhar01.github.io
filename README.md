Logs of a Gopher living in the Linux shell...

[Gopher's log](https://dhar01.github.io/)

# About the blog

- Static site generator: [Hugo](https://gohugo.io/) (extended, 0.171.2 or newer; PaperMod needs at least 0.158)
- Theme: [hugo-PaperMod](https://github.com/adityatelange/hugo-PaperMod), a git submodule in `themes/PaperMod/`. The theme files are never edited; every change is an override in `layouts/` or `assets/`.
- Hosting: GitHub Pages, built and deployed by `.github/workflows/hugo.yaml` on every push to `main`.
- Icons: [Simple Icons](https://simpleicons.org/)

# Home page

The home page shows a terminal-style intro, then the latest posts from three sections:

```
build ▾      digs · logs · wiki
```

| Section | Folder | What goes here |
|---|---|---|
| Digs | `content/digs/` | Long, deep write-ups about code and about the world |
| Logs | `content/logs/` | Today I learned: small dated notes, one idea or one new word each. Any post can link a log with `[[word]]` |
| Wiki | `content/wiki/` | Living reference pages for tools (systemctl, journalctl…) |

Which sections appear on the home page is set by `mainSections` in `config.yaml`.

# Writing

Every section has an archetype in `archetypes/`, so `hugo new` fills in the front matter:

```sh
hugo new digs/my-topic.md           # starts as a draft
hugo new logs/my-thing.md
hugo new wiki/my-tool.md
```

Set `draft: false` when a post is ready.

## Things you can use inside posts

- **Concept links:** `[[reliability]]` or `[[reliability|shown text]]` links to the log with that title (or with that word in its `terms:`), with its `description` as a tooltip. The log lists every post that links to it under "Mentioned in". Unknown words stay plain text, and code blocks are left alone.
- **YouTube:** `{{< yt "VIDEO_ID" >}}` shows a thumbnail that plays the video inside the post (youtube-nocookie, nothing loads until it is clicked).
- **Quotes:** start each line with `>`.
- **Drafted by Claude:** `claude: true` marks a post Claude drafted. Until you review it, the byline says Claude and the end of the post says "Drafted by Claude, not yet tested or edited by me." After you have run the commands, fixed what differs on your machine and added your own notes (a "Where I used this" paragraph works well), add `reviewed: true`: the byline becomes your name and the note becomes "Drafted with Claude, tested and edited by me." An `author:` in the front matter always wins.
- **Questions:** a `questions:` block in the front matter, with `starter`, `intermediate` and `professional` lists, is shown after the post (after the Claude line, if there is one) as a "Questions" section. They are concept questions for building the basics, not "which command does X".
- **Link-preview cards:** every post gets its own card (its title on the dark, gold-lined design) when someone shares the link. The deploy draws them with `scripts/og_cards.py` before Hugo runs, so there is nothing to do by hand. To see them locally: `python3 scripts/og_cards.py` (needs `pip install pillow fonttools`). Pages without a card, like the home page, use `static/images/share-card.png`.
- **Last-updated date:** wiki pages show the date of their last git commit. A `lastmod:` in the front matter overrides it.
- **Links between posts:** `{{< relref "file-name.md" >}}`.

## Images in posts

1. Shrink the photo first (a phone photo goes from ~4 MB to ~200 KB):

   ```sh
   convert photo.jpg -auto-orient -resize '1600x1600>' -quality 82 -strip cover.jpg
   ```

2. Put it in `static/images/<section>/<post-file-name>/`. For `content/digs/my-post.md`:

   ```text
   static/images/digs/my-post/cover.jpg
   ```

3. Use the shortcode in the post (alt text matters for screen readers and search; the caption is optional and can use Markdown):

   ```text
   {{< img "cover.jpg" "Rack of servers in the office" "My first homelab, 2026" >}}
   ```

   A full URL (`https://...`) or a path starting with `/` is used as it is.

Don't use plain `![](...)` Markdown images for post photos: the shortcode is what makes the move below a one-line change.

### Moving images to Cloudflare R2 (after buying a domain)

1. Create an R2 bucket and connect it to a subdomain such as `img.yourdomain.com`.
2. Copy `static/images/` into the bucket, keeping the same folders (`logs/my-post/cover.jpg`). `rclone` or the AWS CLI work with R2.
3. In `config.yaml`, change `imagesBaseURL: "/images"` to `imagesBaseURL: "https://img.yourdomain.com"`.
4. Check a few posts, then delete the post photos from `static/images/` (keep site files like `share-card.png`).

## Tags

Tags are lowercase, with two words joined by a hyphen and no spaces (`go`, `linux`, `how-to`). Check the existing tags before inventing a new one.

# Running it locally

```sh
git clone --recurse-submodules https://github.com/Dhar01/dhar01.github.io.git
cd dhar01.github.io
hugo server -D        # http://localhost:1313, -D also shows drafts
```

If the theme folder is empty after cloning: `git submodule update --init`.

# Where things live

| What | Where |
|---|---|
| Menus, sections, fonts, home intro | `config.yaml` |
| Fonts per role (English, headings, Bengali, code) | `config.yaml` → `params.fonts`. Inter, Noto Serif Bengali and JetBrains Mono are self-hosted in `static/fonts/` (`assets/css/extended/fonts.css`); any other Google Font name loads from Google |
| Smooth page changes | `fonts.css` (cross-fade between pages) and `layouts/_partials/extend_head.html` (next page prepared on hover) |
| Custom CSS | `assets/css/extended/custom.css` |
| Template overrides | `layouts/` |
| Partials (pieces used inside pages) | `layouts/_partials/` |
| Shortcodes | `layouts/_shortcodes/` |
| AI crawler rules | `layouts/robots.txt` |
| Favicons and images | `static/` |
