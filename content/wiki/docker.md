---
title: "docker: looking inside containers"
date: 2025-06-14T11:30:03+06:00
lastmod: 2025-06-14T11:30:03+06:00
claude: true
showToc: true
TocOpen: false
draft: false
tags: ["docker", "linux"]
---

The commands I reach for when something is running in Docker and I need to see what it is doing. Replace `app` with your container's name or ID (the first few characters of the ID are enough).

## What is running?

```bash
docker ps                 # running containers
docker ps -a              # include stopped ones
docker images             # images on this machine
docker volume ls          # volumes
docker network ls         # networks
```

A shorter `docker ps` with only the columns I care about:

```bash
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
```

## Logs

```bash
docker logs app                   # everything so far
docker logs -f app                # follow, like tail -f
docker logs --tail 100 -f app     # last 100 lines, then follow
docker logs --since 10m app       # only the last 10 minutes
docker logs -t app                # add timestamps
```

`docker logs` shows what the process writes to stdout and stderr. If the app writes to a file inside the container instead, read it with `docker exec` (below).

## Get a shell inside

```bash
docker exec -it app sh        # most images have sh
docker exec -it app bash      # if bash is installed
docker exec app env           # print the environment variables
docker exec app cat /etc/os-release
```

`exit` (or Ctrl+D) leaves the shell; the container keeps running.

## Inspect the details

`docker inspect app` prints everything as JSON. `-f` picks one field:

```bash
docker inspect -f '{{.State.Status}}' app          # running, exited, ...
docker inspect -f '{{.State.Health.Status}}' app   # only if the image has a healthcheck
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' app
docker inspect -f '{{json .Config.Env}}' app
docker inspect -f '{{json .Mounts}}' app           # which folders/volumes are mounted
```

## Ports, processes, resources

```bash
docker port app               # which host ports map to which container ports
docker top app                # processes running inside
docker stats                  # live CPU / memory / network for all containers
docker stats --no-stream      # one snapshot instead of a live view
docker diff app               # files added (A), changed (C) or deleted (D) since start
```

## Copy files in and out

```bash
docker cp app:/etc/nginx/nginx.conf .        # container -> here
docker cp ./config.yaml app:/app/config.yaml # here -> container
```

## Images

```bash
docker history myimage        # the layers and the command that made each one
docker image inspect myimage  # full details as JSON
```

## Disk space

```bash
docker system df              # how much space images, containers, volumes and build cache use
docker image prune            # remove dangling (untagged) images
docker system prune           # remove stopped containers, unused networks, dangling images, build cache
```

`docker system prune` asks before deleting. Add `-a` to also remove every image no container is using, and `--volumes` to remove unused volumes. Volumes hold data (databases!), so think twice before that one.

## Docker Compose

The same ideas, by service name instead of container name, run from the folder with `compose.yaml`:

```bash
docker compose ps
docker compose logs -f api
docker compose exec api sh
docker compose config         # the final config after variables are filled in
```

## Watch what Docker does

```bash
docker events                 # starts, stops, crashes, as they happen
```

## Without sudo

Adding yourself to the `docker` group lets you run these without `sudo` (log out and back in afterwards):

```bash
sudo usermod -aG docker $USER
```

Being in the `docker` group is effectively the same as having root on that machine, so only do this for your own user.
