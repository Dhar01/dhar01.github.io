---
title: "cron: running things on a schedule"
date: 2026-08-09T11:30:03+06:00
lastmod: 2026-08-09T11:30:03+06:00
claude: true
showToc: true
TocOpen: false
draft: false
tags: ["linux"]
---

cron runs commands at set times: backups at night, a cleanup every hour, a report every Monday.

## Your crontab

```bash
crontab -e     # edit your jobs (opens an editor)
crontab -l     # list them
crontab -r     # delete ALL of them, without asking
```

Before trying anything risky, keep a copy: `crontab -l > ~/crontab.bak`.

## The five fields

```text
┌──── minute (0-59)
│ ┌──── hour (0-23)
│ │ ┌──── day of month (1-31)
│ │ │ ┌──── month (1-12)
│ │ │ │ ┌──── day of week (0-7, Sunday is 0 or 7)
│ │ │ │ │
* * * * *  command
```

| Schedule | Means |
|---|---|
| `*/5 * * * *` | every 5 minutes |
| `0 * * * *` | every hour, on the hour |
| `0 2 * * *` | every day at 02:00 |
| `30 9 * * 1-5` | 09:30, Monday to Friday |
| `0 0 1 * *` | midnight on the 1st of every month |
| `@reboot` | once, when the machine starts |
| `@daily` | same as `0 0 * * *` |

Times are in the server's time zone (`timedatectl` shows it). [crontab.guru](https://crontab.guru/) explains any line in plain words.

## Why didn't my job run?

cron starts jobs with almost no environment: a tiny `PATH`, no aliases, your home as the folder. Most "works in my terminal, not in cron" problems come from that.

- Use full paths: `/usr/bin/pg_dump`, not `pg_dump` (`which pg_dump` tells you the path).
- Or set them at the top of the crontab:

```text
SHELL=/bin/bash
PATH=/usr/local/bin:/usr/bin:/bin
```

- `%` means "new line" to cron. Escape it as `\%`, for example in dates:

```text
0 2 * * * /usr/bin/pg_dump mydb > /home/user/backups/mydb-$(date +\%F).sql
```

## Save the output

Without this, the output is lost (or mailed somewhere nobody reads):

```text
0 2 * * * /home/user/bin/backup.sh >> /home/user/logs/backup.log 2>&1
```

`2>&1` sends errors to the same file, which is usually where the answer is.

## Did cron start it at all?

```bash
grep CRON /var/log/syslog       # Debian/Ubuntu
journalctl -u cron              # Debian/Ubuntu with systemd ("crond" on Fedora/RHEL)
```

## Don't let runs pile up

If a job can take longer than its interval, `flock` skips a run while the previous one is still going:

```text
*/5 * * * * /usr/bin/flock -n /tmp/sync.lock /home/user/bin/sync.sh
```

## System-wide jobs

`/etc/crontab` and files in `/etc/cron.d/` have an extra field, the user to run as:

```text
0 3 * * * root /usr/local/bin/cleanup.sh
```

The `systemd` alternative is a timer; `systemctl list-timers` shows the ones already on the machine.
