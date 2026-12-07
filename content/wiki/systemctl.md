---
title: "systemctl: managing services"
date: 2023-03-20T11:30:03+06:00
showToc: true
TocOpen: false
draft: false
tags: ["linux"]
---

`systemctl` controls `systemd`, the service manager on most Linux distributions.

## Service management

```bash
sudo systemctl start app.service
sudo systemctl stop app.service
sudo systemctl restart app.service

# re-read config without stopping (only if the service supports reloading)
sudo systemctl reload app.service
sudo systemctl reload-or-restart app.service

# start automatically at boot (or not)
sudo systemctl enable app.service
sudo systemctl disable app.service

# enable and start in one step
sudo systemctl enable --now app.service
```

The `.service` suffix is optional: `systemctl restart nginx` works too.

## Checking status

```bash
systemctl status app.service

systemctl is-active app.service
systemctl is-enabled app.service
systemctl is-failed app.service
```

For the service's full logs, see [journalctl](/wiki/journalctl/): `journalctl -u app.service`.

## System state overview

```bash
# list active units
systemctl list-units
systemctl              # same as above

systemctl list-units --all
systemctl list-units --all --state=inactive
systemctl list-units --type=service

# units that failed to start
systemctl --failed

# scheduled timers (systemd's cron)
systemctl list-timers
```

To see every unit file in the system paths, including ones `systemd` has not tried to load:

```bash
systemctl list-unit-files
```

The states you'll see most:

- `enabled`: starts at boot.
- `disabled`: installed but won't start at boot.
- `static`: the unit file has no `[Install]` section, so it can't be enabled directly. It only starts when another unit needs it.
- `masked`: linked to `/dev/null`, so it can't be started at all, not even by hand *(see [Masking](#masking-and-unmasking-units))*.

## Unit management

### Show a unit file

To display the unit file `systemd` has loaded, including any overrides:

```bash
systemctl cat app.service
```

### Display dependencies

To see a unit's dependency tree:

```bash
systemctl list-dependencies app.service
```

### Check unit properties

To see a unit's low-level properties:

```bash
systemctl show app.service
```

To see one property *(property names are case-sensitive)*:

```bash
systemctl show app.service -p Conflicts
```

## Editing unit files

```bash
sudo systemctl edit app.service
```

This opens an empty file for adding or overriding settings. It is saved as `/etc/systemd/system/app.service.d/override.conf`; for `nginx.service`, the directory is `nginx.service.d`. When the unit loads, `systemd` merges this snippet with the original unit file, and the snippet's settings win.

To edit the whole unit file instead of a snippet:

```bash
sudo systemctl edit --full nginx.service
```

`systemctl edit` reloads `systemd` for you when you save. If you create, change or delete unit files **by hand**, reload yourself, then restart the service:

```bash
sudo systemctl daemon-reload
sudo systemctl restart app.service
```

## Masking and unmasking units

Masking makes a unit completely unstartable, automatically or by hand, by linking it to `/dev/null`:

```bash
sudo systemctl mask app.service
```

To undo it:

```bash
sudo systemctl unmask app.service
```

## Targets

Targets group units together, much like the old runlevels. Unlike runlevels, several targets can be active at the same time. An active target means `systemd` has tried to start all of its units.

```bash
# every available target
systemctl list-unit-files --type=target

# the active ones
systemctl list-units --type=target
```

The default target is the one the system boots into:

```bash
systemctl get-default
sudo systemctl set-default multi-user.target    # boot to a text console
sudo systemctl set-default graphical.target     # boot to a desktop
```

## Power and rescue

```bash
sudo systemctl rescue      # rescue (single-user) mode
sudo systemctl halt        # stop the system without powering off
sudo systemctl poweroff    # full shutdown
sudo systemctl reboot      # restart
```

## User services

Add `--user` to manage services that run as your own user, with no `sudo` needed:

```bash
systemctl --user status app.service
```
