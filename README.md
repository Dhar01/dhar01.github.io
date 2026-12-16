Logs of a Gopher living in the Linux shell...

[Gopher's log](https://dhar01.github.io/)

# About the blog

- Static site generator: [Hugo](https://gohugo.io/) (extended, 0.171.2 or newer; PaperMod needs at least 0.158)
- Theme: [hugo-PaperMod](https://github.com/adityatelange/hugo-PaperMod), a git submodule in `themes/PaperMod/`. The theme files are never edited; every change is an override in `layouts/` or `assets/`.
- Hosting: GitHub Pages, built and deployed by `.github/workflows/hugo.yaml` on every push to `main`.
- Icons: [Simple Icons](https://simpleicons.org/)

# Site structure

The header menu has three dropdowns and two links:

```
build ▾      digs · experiments · logs · wiki  (technical writing + experiments on myself)
write ▾      musings · poems · reView · stories   (creative writing)
maxims
grep
/etc ▾       me:   margins · rewind
             find: timeline · index
```

The home page shows a terminal-style intro, then the latest posts from **digs**, **logs** and **wiki** (`mainSections` in `config.yaml`). It is kept quiet on purpose: the footer links (about · index · rss) are hidden there. The /etc menu shows only on the about page. Search (grep) leaves out margins, musings, extra and experiments (`layouts/index.json`). `params.profileMode.enabled: true` switches to PaperMod's profile page (photo, "Gopher's log", one line, icons, buttons) instead.

## Sections

| Section | Folder | What goes here | Home page | Site RSS |
|---|---|---|---|---|
| Digs | `content/digs/` | Long, deep write-ups about code and about the world | yes | yes |
| Experiments | `content/experiments/` | Experiments I run on myself (gym habit, learning guitar…). One post per experiment, written as a growing day log (`Day 01:`, `Day 02:`…). No tags. Shows "started" and "updated" dates | no | no (has its own `/experiments/index.xml`) |
| Logs | `content/logs/` | Today I learned: small dated notes, one idea or one new word each. Any post can link a log with `[[word]]` | yes | yes |
| Wiki | `content/wiki/` | Living reference pages for tools (systemctl, journalctl…) | yes | yes |
| Maxims | `content/maxims/` | One-line principles (optional `source:`) | no | yes |
| Musings | `content/musings/` | Short pieces: thoughts, puja times, writing that isn't addressed to anyone. Tag: `musings` | no | yes |
| ReView | `content/review/` | Books, movies, series, anime and music | no | yes |
| Stories | `content/stories/` | Fiction | no | yes |
| Poems | `content/poems/` | Poems | no | yes |
| Margins | `content/margins/` | Writing about me and my own life only | no | no (has its own `/margins/index.xml`) |
| Extra | `content/extra/` | Things close to me but not about me (anime essays, football…) | no | no |

Single pages: `content/about.md`, `content/timeline.md` (every post by year), `content/grep.md` (search), `content/rewind.md` ("on this day" from past years). Tags live at `/index/`.

Sections listed in `hiddenSections` (margins, extra, experiments) are left out of the site-wide RSS feed. `archiveSections` decides what shows on the timeline.

Old addresses from before the December 2026 rename (`/journal/`, `/explorations/`, `/til/`, `/interns/`, `/archives/`, `/memories/`, `/search/`, `/tags/`) still work: posts and section pages redirect through `aliases:`, and `layouts/404.html` catches the rest.

# Writing

Every section has an archetype in `archetypes/`, so `hugo new` fills in the front matter:

```sh
hugo new digs/my-topic.md           # starts as a draft
hugo new experiments/my-thing.md   # one post per experiment; keep adding days to it
hugo new logs/my-thing.md
hugo new wiki/my-tool.md
hugo new maxims/my-maxim.md
hugo new musings/my-piece.md        # starts as a draft
hugo new review/my-review.md        # starts as a draft
hugo new stories/my-story.md        # starts as a draft
hugo new poems/my-poem.md
hugo new margins/my-entry.md        # starts as a draft
hugo new extra/my-thing.md          # starts as a draft
```

Set `draft: false` when a post is ready.

## Things you can use inside posts

- **Concept links:** `[[reliability]]` or `[[reliability|shown text]]` links to the log with that title (or with that word in its `terms:`), with its `description` as a tooltip. The log lists every post that links to it under "Mentioned in". Unknown words stay plain text, and code blocks are left alone.
- **YouTube:** `{{< yt "VIDEO_ID" >}}` shows a thumbnail that plays the video inside the post (youtube-nocookie, nothing loads until it is clicked).
- **Quotes:** start each line with `>`. In musings, review, margins, stories, poems and extra the quote becomes a card in the middle of the post, text on the left. To name who said it, make the last line start with an em dash `—`; it goes to the bottom right inside the card:

  ```text
  > I want to know what 'I love you' means.
  >
  > — Violet Evergarden
  ```

  In the technical sections quotes keep the normal style.
- **Drafted by Claude:** `claude: true` marks a post Claude drafted. Until you review it, the byline says Claude and the end of the post says "Drafted by Claude, not yet tested or edited by me." After you have run the commands, fixed what differs on your machine and added your own notes (a "Where I used this" paragraph works well), add `reviewed: true`: the byline becomes your name and the note becomes "Drafted with Claude, tested and edited by me." An `author:` in the front matter always wins.
- **Questions:** a `questions:` block in the front matter, with `starter`, `intermediate` and `professional` lists, is shown after the post (after the Claude line, if there is one) as a "Questions" section. They are concept questions for building the basics, not "which command does X".
- **Link-preview cards:** every post gets its own card (its title on the dark, gold-lined design) when someone shares the link. The deploy draws them with `scripts/og_cards.py` before Hugo runs, so there is nothing to do by hand. To see them locally: `python3 scripts/og_cards.py` (needs `pip install pillow fonttools`). Pages without a card, like the home page, use `static/images/share-card.png`.
- **Last-updated date:** wiki pages show the date of their last git commit. A `lastmod:` in the front matter overrides it.
- **Links between posts:** `{{< relref "file-name.md" >}}`.
- **Review posters:** save the poster as `static/images/review/<post-file-name>/poster.jpg` (about 600x900, shrunk as in "Images in posts") and add `poster: "poster.jpg"` to the front matter, plus `poster_source:` with the page you took it from (e.g. the TMDB page), which is credited under the picture. It shows at the top of the review, with a line under it linking to the `ref:` page (IMDb / Goodreads). For a book with no poster file, `isbn: "…"` plus `openlibrary: "OL…W"` shows the Open Library cover instead.
- **Reviews:** add `ref: "https://www.imdb.com/title/…"` or a Goodreads URL to the front matter to show an IMDb / Goodreads button under the title.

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

Tags are plain lowercase English where possible (`music`, `movies`, `books`, `anime`, `tour`, `convo`…) and Bengali where the name is Bengali (`চিঠি`, `চন্দ্রা`…). Two words are joined with a hyphen and no spaces (`happy-birthday`, `শঙ্খ-নীর`); English is always lowercase. Check `/index/` before inventing a new one.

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
| Template overrides | `layouts/` (header, home intro, lists, single page, timeline, rewind, 404 redirects, RSS, search index) |
| Partials (pieces used inside pages) | `layouts/_partials/` |
| Shortcodes | `layouts/_shortcodes/` |
| AI crawler rules | `layouts/robots.txt` |
| Favicons and images | `static/` |
