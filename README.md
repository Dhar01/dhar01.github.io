Logs of a Gopher living in the Linux shell...

[Gopher's log](https://dhar01.github.io/)


# About Blog

- Static website generator: [Hugo](https://gohugo.io/)
- Theme of the website: [hugo-PaperMod](https://github.com/adityatelange/hugo-PaperMod)
- Host: [GitHub](https://github.com/Dhar01/dhar01.github.io)
- Blog is deployed with GitHub Pages.
- For icons: [Simple Icons](https://simpleicons.org/)

# Sections

| Section | Folder | On home page | New file |
|---|---|---|---|
| Logs (long technical posts) | `content/logs/` | yes | `hugo new logs/my-post.md` (starts as a draft) |
| Explorations (deep dives outside code) | `content/explorations/` | yes | `hugo new explorations/my-topic.md` (starts as a draft) |
| TIL (small dated discoveries) | `content/til/` | no | `hugo new til/my-thing.md` |
| Wiki (living reference pages) | `content/wiki/` | no | `hugo new wiki/my-tool.md` |
| Maxims | `content/maxims/` | no | `hugo new maxims/my-maxim.md` (optional `source:`) |
| Journal (personal writing) | `content/journal/` | no, and not in the main RSS feed | `hugo new journal/my-entry.md` (starts as a draft) |

Fonts are set in `config.yaml` under `params.fonts` (any Google Font).
AI crawler rules live in `layouts/robots.txt`.
