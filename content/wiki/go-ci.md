---
title: "Go CI: the checks every Go project should run"
date: 2026-12-01T11:30:03+06:00
lastmod: 2026-12-01T11:30:03+06:00
claude: true
reviewed: true
questions:
  starter:
    - "What is continuous integration, and what problem does it solve for a team?"
    - "Why should CI run the same checks a developer can run on their own machine?"
    - "What is the difference between a formatter, a linter and a test?"
    - "Why should a failing check stop a pull request from being merged?"
  intermediate:
    - "What is a data race, and why can the race detector only find races that actually happen while the tests run?"
    - "Why can the order tests run in hide bugs, and what does shuffling them reveal?"
    - "What does test coverage measure, and what can high coverage still miss?"
    - "What do go.mod and go.sum each record, and what does checking the checksums protect against?"
    - "Why does govulncheck look at which functions you call instead of only which modules you import?"
  professional:
    - "How do you keep CI fast as the codebase grows?"
    - "What is a flaky test, and what does it cost a team to live with one?"
    - "How can the build pipeline itself be attacked, and how do pinned actions and least-privilege tokens reduce that risk?"
    - "What makes a build reproducible, and why does that matter for releases?"
    - "When should a lint rule fail the build, and when should it only warn?"
showToc: true
TocOpen: false
draft: false
tags: ["go", "ci"]
---

CI *(continuous integration)* runs the same checks on every push and pull request, so a mistake is caught by a machine before it reaches `main`. For a Go project, a handful of tools cover almost everything. Most of them come with Go itself. The short answer to "what is a must-have": `gofmt`, `go vet`, tests with `-race`, `golangci-lint` *(with `gosec` switched on inside it)* and `govulncheck`.

## The must-haves

| Check | Tool | Catches |
|---|---|---|
| Formatting | `gofmt` *(built in)* | code not in standard Go format |
| Suspicious code | `go vet` *(built in)* | wrong `Printf` arguments, copied locks, unreachable code |
| It compiles | `go build ./...` | packages without tests that no longer build |
| Tests + races | `go test -race -shuffle=on` | broken behaviour, data races, tests that depend on order |
| Coverage | `go test -coverprofile` + `go tool cover` | how much code the tests actually run |
| Linting | `golangci-lint` | unchecked errors, dead code, bugs `go vet` misses |
| Security | `gosec` *(run through golangci-lint)* | SQL built from strings, weak crypto, files created world-readable |
| Vulnerabilities | `govulncheck` *(official)* | known security holes in code you actually call |
| Honest dependencies | `go mod tidy -diff`, `go mod verify` | a `go.mod` that doesn't match the code, tampered modules |
| Updates | Dependabot or Renovate | dependencies and actions going stale |

### Formatting and vet

```bash
gofmt -l .        # lists files that aren't formatted; empty output means all good
go vet ./...
```

### Tests, races and coverage

```bash
go test -race -shuffle=on -coverprofile=coverage.out ./...
go tool cover -func=coverage.out | tail -1    # total coverage
go tool cover -html=coverage.out              # line by line, in the browser
```

- `-race` watches memory access while tests run and fails on data races. It slows tests down a few times, which is fine in CI.
- `-shuffle=on` runs tests in a random order, so a test that only passes because another one ran first gets caught. The seed is printed, so a failure can be repeated with `-shuffle=<seed>`.

### golangci-lint

One binary that runs many linters at once. Its default *(`standard`)* set is `errcheck`, `govet`, `ineffassign`, `staticcheck` and `unused`. A small `.golangci.yml` in v2 format:

```yaml
version: "2"
linters:
  default: standard
  enable:
    - errorlint   # errors compared with == instead of errors.Is
    - bodyclose   # HTTP response bodies left open
    - gosec       # common security mistakes
    - revive      # style and naming
formatters:
  enable:
    - gofumpt     # stricter gofmt
    - goimports   # import grouping
```

```bash
golangci-lint run
golangci-lint fmt    # apply the formatters
```

`gosec` doesn't need its own CI step: enabling it here runs it with the other linters. It can be noisy at first; look at each finding, and silence the false ones with a `//nolint:gosec // reason` comment so the reason stays next to the code.

Start small and add linters one at a time; switching everything on at once buries you in warnings.

### govulncheck

```bash
go install golang.org/x/vuln/cmd/govulncheck@latest
govulncheck ./...
```

It checks the Go vulnerability database, but only reports a vulnerability if your code can actually reach the affected function, so there is little noise.

### go.mod and go.sum

```bash
go mod tidy -diff   # Go 1.23+: prints what tidy would change, fails if anything
go mod verify       # downloaded modules still match go.sum
```

## Situational

- **GoReleaser**: if you ship binaries; builds every OS/arch, makes the GitHub release and checksums.
- **hadolint** and **Trivy**: if you ship Docker images; lint the Dockerfile and scan the image.
- **`go generate ./...` then `git diff --exit-code`**: if you have generated code *(mocks, protobuf)*, to make sure it was regenerated.
- **gotestsum**: friendlier test output and JUnit reports.
- **CodeQL**: GitHub's code scanning, supports Go.
- **benchstat**: compare benchmark results before and after a change.

## A complete GitHub Actions workflow

Copy it with the button on the code block, or download the files and drop them into your repo:

- [ci.yml](/files/go-ci/ci.yml) → `.github/workflows/ci.yml`
- [golangci.yml](/files/go-ci/golangci.yml) → `.golangci.yml`
- [dependabot.yml](/files/go-ci/dependabot.yml) → `.github/dependabot.yml`
- [Makefile](/files/go-ci/Makefile) → `Makefile` *(or add the `check` target to yours)*

`.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-go@v6
        with:
          go-version-file: go.mod

      - name: Formatting
        run: |
          unformatted=$(gofmt -l .)
          if [ -n "$unformatted" ]; then echo "$unformatted"; exit 1; fi

      - name: go.mod is tidy
        run: go mod tidy -diff

      - name: Verify modules
        run: go mod verify

      - name: Vet
        run: go vet ./...

      - name: Build
        run: go build ./...

      - name: Test
        run: go test -race -shuffle=on -coverprofile=coverage.out ./...

      - name: Coverage
        run: go tool cover -func=coverage.out | tail -1

  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-go@v6
        with:
          go-version-file: go.mod
      - uses: golangci/golangci-lint-action@v9
        with:
          version: v2.12   # pin a version and bump it on purpose

  vulncheck:
    runs-on: ubuntu-latest
    steps:
      - uses: golang/govulncheck-action@v1
```

The three jobs run in parallel. `setup-go` caches modules and build output between runs, and `permissions: contents: read` keeps the workflow's token from being able to change the repository.

## Dependabot

`.github/dependabot.yml` opens pull requests when a Go module or a GitHub Action has a new version. Your CI then tells you whether the update is safe:

```yaml
version: 2
updates:
  - package-ecosystem: gomod
    directory: /
    schedule:
      interval: weekly
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Run it locally first

A `Makefile` target that runs the same checks, so CI rarely surprises you:

```makefile
check:
	gofmt -l . | (! grep .)
	go mod tidy -diff
	go vet ./...
	go test -race -shuffle=on ./...
	golangci-lint run
	govulncheck ./...
```

Then `make check` before every push.
