---
title: "curl and jq: talking to APIs from the terminal"
date: 2025-10-27T11:30:03+06:00
lastmod: 2025-10-27T11:30:03+06:00
claude: true
showToc: true
TocOpen: false
draft: false
tags: ["linux", "api"]
---

`curl` sends HTTP requests; `jq` reads, filters and reshapes the JSON that comes back. Together they cover most API poking without opening Postman.

## curl basics

```bash
curl https://api.example.com/users          # body only
curl -i https://api.example.com/users       # status line and headers too
curl -I https://api.example.com/users       # headers only (a HEAD request)
curl -v https://api.example.com/users       # everything, including the TLS handshake
curl -sS https://api.example.com/users      # no progress bar, but still show errors
curl -L http://example.com                  # follow redirects
curl -o users.json https://api.example.com/users
```

## Sending data

```bash
curl -X POST https://api.example.com/users \
  -H 'Content-Type: application/json' \
  -d '{"name": "Abir"}'

curl --json '{"name": "Abir"}' https://api.example.com/users   # curl 7.82+: sets the JSON headers for you
curl -X DELETE https://api.example.com/users/42
```

## Auth

```bash
curl -H "Authorization: Bearer $TOKEN" https://api.example.com/me
curl -u user:password https://api.example.com/admin            # basic auth
```

Keep tokens in environment variables, not typed into commands that end up in shell history.

## Is it up, and how fast?

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://api.example.com/health
curl -s -o /dev/null -w 'status %{http_code}, %{time_total}s\n' https://api.example.com/users
curl --max-time 10 --retry 3 https://api.example.com/health
```

## jq: read the JSON

For a response like:

```json
{"data": [{"id": 1, "email": "a@x.com", "status": "active"},
          {"id": 2, "email": "b@x.com", "status": "blocked"}], "total": 2}
```

```bash
curl -s $URL | jq .                                   # pretty-print
curl -s $URL | jq '.total'                            # one field
curl -s $URL | jq 'keys'                              # top-level field names
curl -s $URL | jq '.data | length'                    # how many items
curl -s $URL | jq '.data[0]'                          # first item
curl -s $URL | jq -r '.data[].email'                  # one value per line, no quotes
curl -s $URL | jq '.data | map(.id)'                  # [1, 2]
curl -s $URL | jq -c '.data[] | {id, email}'          # pick fields, one compact line each
curl -s $URL | jq '.data[] | select(.status == "active")'
curl -s $URL | jq --arg s blocked '.data[] | select(.status == $s) | .email'
```

- `-r` prints raw strings (no quotes), handy for feeding other commands.
- `-c` prints each result on one line.
- `--arg name value` passes a shell value into the filter safely, instead of pasting it into the quotes.

`jq` also works on files: `jq '.data[].email' users.json`.
