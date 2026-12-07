---
title: "ss and lsof: what is using that port (or file)?"
date: 2026-01-15T11:30:03+06:00
lastmod: 2026-01-15T11:30:03+06:00
claude: true
reviewed: true
questions:
  starter:
    - "What is a port, and why can only one process listen on the same address and port at a time?"
    - "What is the difference between TCP and UDP?"
    - "What is the difference between listening on 0.0.0.0 and on 127.0.0.1?"
    - "What is a process ID, and where does it come from?"
  intermediate:
    - "What is a socket, and why does Linux treat it like a file?"
    - "What are the TCP connection states such as LISTEN, ESTABLISHED and TIME-WAIT, and how does a connection move between them?"
    - "Why do ports below 1024 need special privileges?"
    - "What is the difference between SIGTERM and SIGKILL, and why try the first one first?"
    - "How can a file that has been deleted still use disk space?"
  professional:
    - "What is TIME-WAIT for, and how can a busy client run out of local ports?"
    - "What is the listen backlog, and what happens to new clients when it is full?"
    - "What are file descriptor limits, and what fails when a service reaches them?"
    - "What do SO_REUSEADDR and SO_REUSEPORT change, and when are they used?"
    - "How do network namespaces and containers change what you see from the host?"
showToc: true
TocOpen: false
draft: false
tags: ["linux", "networking"]
---

For "address already in use", "is my server even listening?" and "the disk is full but I deleted the logs". `ss` comes with Linux *(it replaced `netstat`)*; `lsof` may need `sudo apt install lsof`.

Run both with `sudo` to see processes that belong to other users; without it, the process column is empty for them.

## What is listening?

```bash
sudo ss -tulpn
```

- `-t` TCP, `-u` UDP, `-l` listening only
- `-p` show the process, `-n` numbers instead of names *(`:80`, not `:http`)*

`0.0.0.0:8080` or `*:8080` means reachable from outside *(firewall permitting)*; `127.0.0.1:8080` means this machine only.

## Who has port 8080?

```bash
sudo ss -ltnp 'sport = :8080'
sudo lsof -i :8080 -P -n
sudo fuser 8080/tcp          # just the PID
```

Stop it with `kill PID` *(polite)*, and `kill -9 PID` only if it ignores that. `sudo fuser -k 8080/tcp` kills whatever holds the port in one go, so be sure what it is first.

## Connections

```bash
ss -tn state established     # open TCP connections
ss -tn dst 10.0.0.5          # connections to one address
ss -s                        # summary counts
sudo lsof -i -P -n | grep LISTEN
```

## Files

```bash
sudo lsof /var/log/app.log   # who has this file open
sudo lsof -p 1234            # every file one process has open
sudo lsof +D /var/log        # everything open under a folder (slow on big folders)
```

## "Disk full, but I deleted the file"

A deleted file keeps using space as long as a process still has it open. Find them:

```bash
sudo lsof +L1
```

Restarting the process that holds the file *(often a log writer)* frees the space.
