---
title: "ssh, scp and rsync: working on other machines"
date: 2025-03-08T11:30:03+06:00
lastmod: 2025-03-08T11:30:03+06:00
claude: true
reviewed: true
questions:
  starter:
    - "What problem does SSH solve that older remote-login tools like Telnet did not?"
    - "What is the difference between a public key and a private key, and which one goes on the server?"
    - "What is a host key, and why does SSH ask you to trust it on the first connection?"
    - "What is the difference between copying files and synchronising folders?"
  intermediate:
    - "How does public-key login prove who you are without ever sending your private key?"
    - "What does an SSH tunnel do, and why is it often safer than opening a port to the internet?"
    - "How does rsync work out which parts of a file have changed?"
    - "What is an SSH agent, and what risk comes with agent forwarding?"
  professional:
    - "How do the two sides of an SSH connection agree on encryption keys, and what attacks does that protect against?"
    - "What does each common SSH hardening step (no passwords, no root login, allowed users) defend against?"
    - "What are SSH certificates, and why do larger teams prefer them to copying public keys around?"
    - "How would you design backups so that a mistake or ransomware on the source machine cannot destroy the copies?"
showToc: true
TocOpen: false
draft: false
tags: ["linux", "ssh"]
---

`ssh` logs into another machine, `scp` copies a few files, and `rsync` keeps whole folders in sync. All three use the same login and keys.

## Log in

```bash
ssh user@203.0.113.10             # default port 22
ssh -p 2222 user@203.0.113.10     # another port
ssh -i ~/.ssh/work_key user@host  # a specific key
ssh user@host 'df -h'             # run one command and come back
```

## Keys instead of passwords

```bash
ssh-keygen -t ed25519 -C "you@example.com"   # creates ~/.ssh/id_ed25519 and id_ed25519.pub
ssh-copy-id user@host                        # puts the public key on the server
```

The `.pub` file is safe to share; the other one never leaves your machine. SSH refuses keys that other users can read:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/id_ed25519
```

## Short names in ~/.ssh/config

```text
Host prod
    HostName 203.0.113.10
    User deploy
    Port 2222
    IdentityFile ~/.ssh/work_key
```

Now `ssh prod`, `scp file prod:` and `rsync ... prod:` all use those settings.

## Reach a port on the server *(tunnel)*

Use the server's Postgres as if it were local, without opening it to the internet:

```bash
ssh -L 5433:localhost:5432 prod
# in another terminal:
psql -h localhost -p 5433 -U myuser mydb
```

Go through a bastion *(jump)* host to reach a private machine:

```bash
ssh -J user@bastion user@10.0.0.5
```

## "Host key has changed" warning

If the server was rebuilt, its key really did change. Remove the old one, then connect again:

```bash
ssh-keygen -R 203.0.113.10
```

If you don't know why it changed, stop and find out first: this warning is how SSH spots someone pretending to be your server.

## scp: copy a few files

```bash
scp report.pdf prod:/home/deploy/          # here -> server
scp prod:/var/log/app.log .                # server -> here
scp -r ./site prod:/var/www/               # a whole folder
scp -P 2222 file user@host:                # port is a capital P for scp
```

## rsync: copy only what changed

```bash
rsync -avz ./site/ prod:/var/www/site/
```

- `-a`: keep permissions, times and links, and go into subfolders.
- `-v`: list what is copied. `-z`: compress on the way.
- `-P`: show progress and resume half-copied files.

The trailing slash matters: `./site/` copies what is inside `site`; `./site` copies the folder itself, so you end up with `/var/www/site/site`.

```bash
rsync -avzn ./site/ prod:/var/www/site/                 # -n: dry run, only show what would happen
rsync -avz --delete ./site/ prod:/var/www/site/         # also delete files that are gone here
rsync -avz --exclude '.git' --exclude 'node_modules' ./app/ prod:/srv/app/
rsync -avz -e 'ssh -p 2222' ./site/ user@host:/var/www/ # a non-default port
```

Run `--delete` with `-n` first: it removes files on the destination that don't exist in the source.
