---
title: "logrotate: rotating log files"
date: 2023-05-10T11:30:03+06:00
showToc: true
TocOpen: false
draft: false
tags: ["linux"]
---

**logrotate** is a system utility that rotates, compresses and removes old log files automatically, so logs don't fill up the disk.

```bash
logrotate --version
man logrotate
```

## Where the configuration lives

- `/etc/logrotate.conf`: the default settings. It also has an `include /etc/logrotate.d` line that pulls in every file from that directory.
- `/etc/logrotate.d/`: one file per package or service *(nginx, apt, rsyslog, …)*.

On Debian and Ubuntu, `logrotate.conf` rotates **weekly** and keeps **4** old copies *(`rotate 4`)*. It also creates a fresh, empty log file after each rotation *(`create`)*. Ubuntu additionally sets `su root adm`, which runs rotations as root with the `adm` group. Check your own `/etc/logrotate.conf` to see what your distribution sets.

## Example

```conf
/var/log/apt/term.log {
  rotate 12
  monthly
  compress
  missingok
  notifempty
}

/var/log/apt/history.log {
  rotate 12
  monthly
  compress
  missingok
  notifempty
}
```

Settings inside a block override the defaults from `logrotate.conf` for that log only.

- `rotate 12`: keep twelve old log files.
- `monthly`: rotate once a month *(`daily`, `weekly` and `yearly` also exist)*.
- `compress`: compress rotated files. This uses `gzip` by default, so the files end in `.gz`. The `compresscmd` option changes the program.
- `missingok`: don't report an error if the log file is missing.
- `notifempty`: don't rotate the log if it is empty.

Other options you will see often:

- `delaycompress`: compress one rotation later. This helps programs that keep writing to the previous file for a while.
- `copytruncate`: copy the log and then empty the original, for programs that can't reopen their log file.
- `size 100M`: rotate as soon as the file reaches 100 MB, whatever the schedule.
- `dateext`: name rotated files with a date *(`app.log-20231115`)* instead of a number *(`app.log.1`)*.
- `postrotate` … `endscript`: commands to run after rotating, such as telling nginx to reopen its logs.

## Test a configuration

```bash
sudo logrotate --debug /etc/logrotate.conf
```

`--debug` *(`-d`)* is a dry run: it prints what *would* happen and changes nothing.

## Your own config, without root

logrotate remembers when it last rotated each file in a **state file**. On Debian/Ubuntu that file is `/var/lib/logrotate/status`, and a normal user can't write to it. When you run logrotate as yourself with your own config, give it a state file you own:

```bash
logrotate /home/user/logrotate.conf --state /home/user/logrotate-state --verbose
```

To rotate right now, even if the schedule says it isn't time yet, add `--force` *(`-f`)*:

```bash
logrotate --force /home/user/logrotate.conf --state /home/user/logrotate-state --verbose
```

## How logrotate runs

System-wide, logrotate already runs once a day: through a systemd timer on most modern distributions, or through `/etc/cron.daily/logrotate` on older ones.

```bash
systemctl list-timers logrotate.timer
```

For your own config, add a cron job with `crontab -e`. This runs it every hour:

```cron
0 * * * * /usr/sbin/logrotate /home/user/logrotate.conf --state /home/user/logrotate-state
```

An `hourly` rotation inside a config only works if logrotate itself is run every hour like this. The daily system run is too slow for it.
