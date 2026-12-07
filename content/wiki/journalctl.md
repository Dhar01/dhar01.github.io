---
title: "journalctl: reading systemd logs"
date: 2023-04-30T11:30:03+06:00
showToc: true
TocOpen: false
draft: false
tags: ["linux"]
---

`journalctl` is the command-line tool for reading the logs collected by `systemd-journald`. When persistent storage is on, the journal lives in `/var/log/journal/`; otherwise it is kept in memory under `/run/log/journal/` and disappears on reboot *(see [Keep logs across reboots](#keep-logs-across-reboots))*.

Run `journalctl` on its own to see every entry, oldest first, in a pager.

## Everyday options

- `journalctl --no-pager`: print everything straight to the terminal instead of a pager.
- `journalctl -n 25`: show the 25 most recent entries.
- `journalctl -f`: follow new entries in real time *(like `tail -f`)*.
- `journalctl -r`: newest entries first.
- `journalctl -e`: open the pager at the end of the journal.
- `journalctl -x`: add explanatory help text to entries, where available.
- `journalctl --utc`: show timestamps in UTC.
- `journalctl -k`: kernel messages only *(like `dmesg`)*.
- `journalctl -g "timeout"`: only entries whose message matches a pattern *(`--grep`)*.

A common combination is `journalctl -xe`: jump to the end, with explanations.

## Permissions

A normal user only sees their own logs. To see the whole system journal, use `sudo`, or add the user to the `systemd-journal` group *(on Debian/Ubuntu, the `adm` group works too)*.

## Filter by service

```bash
journalctl -u service_name

sudo journalctl -u ssh      # Debian/Ubuntu; the unit is "sshd" on Fedora/RHEL
```

Add `--user` to read logs of your own user services: `journalctl --user -u app.service`.

## Filter by boot

`-b` shows entries from the current boot. Older boots are counted backwards:

```bash
journalctl -b        # current boot (same as -b 0)
journalctl -b -1     # the boot before this one
journalctl --list-boots
```

`--list-boots` only shows older boots if logs are kept across reboots.

## Filter by time

Plain words work:

```bash
journalctl --since yesterday --until now
```

`yesterday`, `today`, `tomorrow` and `now` are understood, and so are relative times like `"1 hour ago"`.

A date, or a date and time:

```bash
journalctl --since "2023-03-10"

journalctl --since "2023-04-10 15:10:00" --until "2023-07-10"
```

## Filter by process, user or group

Use the journal's fields: `_PID` *(process ID)*, `_UID` *(user ID)* and `_GID` *(group ID)*.

```bash
journalctl _PID=1234
journalctl _UID=1000
```

## Filter by priority

`-p` shows the given priority **and everything more severe**. So `-p 3` *(or `-p err`)* shows errors, critical, alert and emergency messages.

```bash
journalctl -p 3 -xb    # errors and worse, with explanations, current boot
```

| Priority | Name |
|:--------:|------|
| 0 | emerg |
| 1 | alert |
| 2 | crit |
| 3 | err |
| 4 | warning |
| 5 | notice |
| 6 | info |
| 7 | debug |

To pick a range instead, use `FROM..TO`. For example, warnings, notices and info from the current boot:

```bash
journalctl -p 4..6 -b
```

## Combine options

ssh logs from yesterday, with UTC timestamps:

```bash
sudo journalctl -u ssh --since yesterday --utc
```

ssh logs from the current boot only:

```bash
sudo journalctl -u ssh -b
```

## Output formats

- `-o short-iso`: ISO 8601 timestamps.
- `-o cat`: the message only, no metadata.
- `-o json-pretty`: every field, as readable JSON.

## Disk usage and cleanup

```bash
journalctl --disk-usage

sudo journalctl --vacuum-size=500M    # shrink archived logs to about 500 MB
sudo journalctl --vacuum-time=2weeks  # delete archived logs older than two weeks
```

To set a permanent limit, use `SystemMaxUse=` in `/etc/systemd/journald.conf`.

## Keep logs across reboots

In `/etc/systemd/journald.conf`:

```ini
[Journal]
Storage=persistent
```

Then restart the journal service:

```bash
sudo systemctl restart systemd-journald
```

With the default `Storage=auto`, logs are persistent only if `/var/log/journal/` exists. Many distributions create it for you.

## Time zone

Journal timestamps use the system time zone. `timedatectl` shows and changes it:

```bash
timedatectl                              # current time, time zone, NTP status
timedatectl list-timezones               # every available time zone
sudo timedatectl set-timezone Asia/Dhaka # change the time zone
```
