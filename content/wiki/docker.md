---
title: "docker: looking inside containers"
date: 2025-06-14T11:30:03+06:00
lastmod: 2025-06-14T11:30:03+06:00
claude: true
reviewed: true
questions:
  starter:
    - "What is the difference between an image and a container?"
    - "Why does a container stop as soon as its main process exits?"
    - "Containers share the host's kernel. How is that different from a virtual machine, and what does it mean for speed and isolation?"
    - "What happens to data written inside a container when the container is removed?"
    - "Why can't the host reach a port inside a container until that port is published?"
  intermediate:
    - "How do image layers work, and why does the order of instructions in a Dockerfile change how fast rebuilds are?"
    - "What is the difference between a volume and a bind mount, and when would you choose each?"
    - "How do containers on the same user-defined network find each other by name?"
    - "Why does Docker collect what an app writes to stdout and stderr, and what does that mean for how an app should log?"
    - "What happens to the processes in a container when it is asked to stop, and why does PID 1 matter there?"
  professional:
    - "Which Linux kernel features (namespaces, cgroups) make a container, and what does each one isolate or limit?"
    - "Why is membership of the docker group as powerful as root, and what do rootless setups give up to avoid that?"
    - "How do you keep images small and reproducible, and what goes wrong when you depend on the latest tag?"
    - "How is a container being healthy different from it merely running, and how do orchestrators use that difference?"
    - "What can go wrong when a database runs in a container, and how do you protect its data?"
showToc: true
TocOpen: false
draft: false
tags: ["docker", "linux"]
---

The commands I reach for when something is running in Docker and I need to see what it is doing. Replace `app` with your container's name or ID *(the first few characters of the ID are enough)*.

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

`docker logs` shows what the process writes to stdout and stderr. If the app writes to a file inside the container instead, read it with `docker exec` *(below)*.

## Get a shell inside

```bash
docker exec -it app sh        # most images have sh
docker exec -it app bash      # if bash is installed
docker exec app env           # print the environment variables
docker exec app cat /etc/os-release
```

`exit` *(or Ctrl+D)* leaves the shell; the container keeps running.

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

`docker system prune` asks before deleting. Add `-a` to also remove every image no container is using, and `--volumes` to remove unused volumes. Volumes hold data *(databases!)*, so think twice before that one.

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

Adding yourself to the `docker` group lets you run these without `sudo` *(log out and back in afterwards)*:

```bash
sudo usermod -aG docker $USER
```

Being in the `docker` group is effectively the same as having root on that machine, so only do this for your own user.
