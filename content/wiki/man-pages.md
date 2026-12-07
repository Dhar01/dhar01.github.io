---
title: "man: reading manual pages"
date: 2022-10-13T11:30:03+06:00
showToc: true
TocOpen: false
draft: false
tags: ["linux"]
---

`man` displays a program's manual page.

```bash
man program    # program is the name of the command, e.g. man ls
```

On most Linux systems, `man` shows pages through the `less` pager *(set `PAGER` or `MANPAGER` to change it)*. Inside it:

- `/word`: search forward; `n` / `N` jump to the next and previous match.
- `g` / `G`: go to the top and bottom.
- `q`: quit.

## Sections

The manual is split into numbered sections. It covers more than user commands: system administration commands, programming interfaces, file formats and more.

| Section | Contents |
|:-------:|----------|
| `1` | user commands |
| `2` | system calls *(kernel programming interfaces)* |
| `3` | library functions, mostly the C library |
| `4` | special files, usually in `/dev` *(devices and drivers)* |
| `5` | file formats and configuration files |
| `6` | games and amusements |
| `7` | miscellaneous: overviews, conventions, protocols |
| `8` | system administration commands |
| `9` | kernel routines *(non-standard, rarely installed)* |

When a name exists in more than one section, ask for the section you want:

```bash
man <section> <page>

man 5 passwd    # the /etc/passwd file format, not the passwd command
```

`man -a passwd` shows every matching page, one after another.

## Finding the right page

- `man -k keyword` searches page names and short descriptions. It does the same as `apropos keyword`.
- `man -f ls` prints the one-line description of a page. It does the same as `whatis ls`.

Both search an index database. If newly installed pages don't show up, rebuild that index with `sudo mandb`. That works on Debian, Ubuntu, Fedora and most other modern Linux distributions; older Red Hat and BSD systems use `makewhatis` instead.

## Tools to use alongside man pages

- `apropos` / `whatis`: search and describe pages *(as above)*.
- `command --help`: a quick summary from the program itself.
- `info command`: GNU's longer manuals, e.g. `info coreutils`.
- `tldr command`: short, example-first cheat sheets *(a separate package)*.
