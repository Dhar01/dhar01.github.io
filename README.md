Logs of a Gopher living in the Linux shell...

[Gopher's log](https://dhar01.github.io/)

# About the blog

- Static site generator: [Hugo](https://gohugo.io/) (extended, 0.152.0)
- Theme: [hugo-PaperMod](https://github.com/adityatelange/hugo-PaperMod), a git submodule in `themes/PaperMod/`. The theme files are never edited; every change is an override in `layouts/` or `assets/`.
- Hosting: GitHub Pages, built and deployed by `.github/workflows/hugo.yaml` on every push to `main`.
- Icons: [Simple Icons](https://simpleicons.org/)

# Site structure

The header menu has three dropdowns and two links:

```
build ▾      explorations · interns · logs · til · wiki      (technical writing)
write ▾      poems · reView · stories                         (creative writing)
maxims
search
more ▾       me:   journal · memories
             find: archive · tags
```

The home page shows a terminal-style intro, then the latest posts from **logs**, **explorations** and **wiki** (`mainSections` in `config.yaml`).

## Sections

| Section | Folder | What goes here | Home page | Site RSS |
|---|---|---|---|---|
| Logs | `content/logs/` | Long technical posts | yes | yes |
| Explorations | `content/explorations/` | Deep dives outside day-to-day code | yes | yes |
| Wiki | `content/wiki/` | Living reference pages for tools (systemctl, journalctl…) | yes | yes |
| TIL | `content/til/` | Small dated discoveries | no | yes |
| Interns | `content/interns/` | Short concept definitions, linked from any post with `[[word]]` | no | no |
| Maxims | `content/maxims/` | One-line principles (optional `source:`) | no | yes |
| ReView | `content/review/` | Books, movies, series, anime and music | no | yes |
| Stories | `content/stories/` | Fiction | no | yes |
| Poems | `content/poems/` | Poems | no | yes |
| Journal | `content/journal/` | Writing about me and my own life only | no | no (has its own `/journal/index.xml`) |
| Extra | `content/extra/` | Things close to me but not about me (anime essays, football…) | no | no |

Single pages: `content/about.md`, `content/archive.md`, `content/search.md`, `content/memories.md` ("on this day" from past years).

Sections listed in `hiddenSections` (journal, interns, extra) are left out of the site-wide RSS feed. `archiveSections` decides what shows on the archive page.

# Writing

Every section has an archetype in `archetypes/`, so `hugo new` fills in the front matter:

```sh
hugo new logs/my-post.md            # starts as a draft
hugo new explorations/my-topic.md   # starts as a draft
hugo new wiki/my-tool.md
hugo new til/my-thing.md
hugo new interns/my-concept.md      # title starts with a small letter
hugo new maxims/my-maxim.md
hugo new review/my-review.md        # starts as a draft
hugo new stories/my-story.md        # starts as a draft
hugo new poems/my-poem.md
hugo new journal/my-entry.md        # starts as a draft
hugo new extra/my-thing.md          # starts as a draft
```

Set `draft: false` when a post is ready.

## Things you can use inside posts

- **Concept links:** `[[reliability]]` or `[[reliability|shown text]]` links to the page in `content/interns/`, with its `description` as a tooltip. Unknown words stay plain text, and code blocks are left alone. Interns never point to outside sites; put outside links in the post itself as normal Markdown links.
- **YouTube:** `{{< yt "VIDEO_ID" >}}` shows a thumbnail that plays the video inside the post (youtube-nocookie, nothing loads until it is clicked).
- **Asides in brackets:** text inside `( )` is always italic (house style): write `*(like this)*`. After a word with no space, put the stars inside instead: `word(*like this*)`, because Markdown needs a space or punctuation outside the stars.
- **Quotes:** start each line with `>`. In review, journal, stories, poems and extra the quote becomes a card in the middle of the post, text on the left. To name who said it, make the last line start with an em dash `—`; it goes to the bottom right inside the card:

  ```text
  > I want to know what 'I love you' means.
  >
  > — Violet Evergarden
  ```

  In the technical sections quotes keep the normal style.
- **Drafted by Claude:** `claude: true` marks a post Claude drafted. Until you review it, the byline says Claude and the end of the post says "Drafted by Claude, not yet tested or edited by me." After you have run the commands, fixed what differs on your machine and added your own notes (a "Where I used this" paragraph works well), add `reviewed: true`: the byline becomes your name and the note becomes "Drafted with Claude, tested and edited by me." An `author:` in the front matter always wins.
- **Questions:** a `questions:` block in the front matter, with `starter`, `intermediate` and `professional` lists, is shown after the post (after the Claude line, if there is one) as a "Questions" section. They are concept questions for building the basics, not "which command does X".
- **Last-updated date:** wiki pages show the date of their last git commit. A `lastmod:` in the front matter overrides it.
- **Links between posts:** `{{< relref "file-name.md" >}}`.
- **Review posters:** save the poster as `static/images/review/<post-file-name>/poster.jpg` (about 600x900, shrunk as in "Images in posts") and add `poster: "poster.jpg"` to the front matter, plus `poster_source:` with the page you took it from (e.g. the TMDB page), which is credited under the picture. It shows at the top of the review, with a line under it linking to the `ref:` page (IMDb / Goodreads). For a book with no poster file, `isbn: "…"` plus `openlibrary: "OL…W"` shows the Open Library cover instead.
- **Reviews:** add `ref: "https://www.imdb.com/title/…"` or a Goodreads URL to the front matter to show an IMDb / Goodreads button under the title.

## Images in posts

1. Shrink the photo first (a phone photo goes from ~4 MB to ~200 KB):

   ```sh
   convert photo.jpg -auto-orient -resize '1600x1600>' -quality 82 -strip cover.jpg
   ```

2. Put it in `static/images/<section>/<post-file-name>/`. For `content/logs/my-post.md`:

   ```text
   static/images/logs/my-post/cover.jpg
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
4. Check a few posts, then delete the post photos from `static/images/` (keep site files like `cover.png`).

## Tags

Tags are plain lowercase English where possible (`music`, `movies`, `books`, `anime`, `tour`, `convo`…) and Bengali where the name is Bengali (`চিঠি`, `চন্দ্রা`…). Check `/tags/` before inventing a new one.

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
| Fonts per role (English, headings, Bengali, code) | `config.yaml` → `params.fonts` (any Google Font) |
| Custom CSS | `assets/css/extended/custom.css` |
| Template overrides | `layouts/` (header, home intro, lists, single page, archive, memories, interns, RSS, search index) |
| Shortcodes | `layouts/shortcodes/` |
| AI crawler rules | `layouts/robots.txt` |
| Favicons and images | `static/` |
