---
title: "Harness engineering Todo: Principles"
date: 2026-12-16T15:51:57+06:00
draft: false
pinned: true
showToc: true
TocOpen: false
tags: ["engineering"]
---

> Source: the 14 lectures in [harness engineering lecture](https://walkinglabs.github.io/learn-harness-engineering/en/).
>
> I highly encourage to read the lectures and enjoy the beauty of engineering, again.

A harness is everything outside the model weights.

The lectures split it into five subsystems (*instructions, tools, environment, state, feedback*) and add scope control, observability, clean handoff, and automation on top. Of these, the feedback subsystem usually gives the highest return for the lowest cost (<ins>L02</ins>), so the order below is not the order of implementation.

## 1. Diagnose before building

- [ ] **Keep a failure log.** For every agent task that fails or needs rework, record the task, the outcome, and the layer that caused it: task, specification, context, environment, verification, or state. (<ins>L01</ins>)
  - **Done when**: the log exists in the repo and is used to pick the next harness improvement.
- [ ] **Fix the harness before changing the model.** If the same model succeeds on similar, well-specified tasks, treat the failure as a harness defect. (<ins>L01</ins>)
- [ ] **Write a definition of done for every task as commands.** "Tests pass, lint is clean, build succeeds" with the exact commands, not a description. (<ins>L01</ins>, <ins>L09</ins>)
- [ ] **Measure component value by ablation.** Remove one harness component at a time on a fixed task set and compare results. Use failure attribution, not ablation alone, to locate the bottleneck. (<ins>L02</ins>)

## 2. Make the repository the system of record

- [ ] **Run the fresh-session test.** A new session with no verbal context must answer from the repo alone: what is this system, how is it organized, how do I run it, how do I verify it, where is the work now. (<ins>L03</ins>)
  - **Done when**: all five answers are found in files, and each answer points to one canonical location.
- [ ] **Move decisions out of chat, tickets, and heads into versioned files.** Architecture decisions, constraints, and the reasons behind them. (<ins>L03</ins>)
- [ ] **Keep knowledge next to the code it governs.** A short doc in a module directory beats a section in a global file. (<ins>L03</ins>)
- [ ] **Update docs in the same change as the code.** Stale documentation is worse than none, because the agent trusts it. Add CI checks for drift where the fact is mechanically checkable (*versions, command names, file paths*). (<ins>L03</ins>)

## 3. Instructions: a short router, not an encyclopedia

- [ ] **Keep the entry file (`AGENTS.md` / `CLAUDE.md`) at 50 to 200 lines.** It holds the project overview, first-run and verification commands, global hard constraints, and links to topic docs with a one-line "read this when" condition. (<ins>L02</ins>, <ins>L04</ins>)
- [ ] **Limit global hard constraints to about 15** and place them at the top or bottom of the file, never in the middle (*"lost in the middle"*). (<ins>L04</ins>)
- [ ] **Split everything else into topic docs of 50 to 150 lines**, loaded only when the task needs them. (<ins>L04</ins>)
- [ ] **Give every fact one canonical home.** Do not repeat the same rule, version, or command in several files; link to the source instead. (<ins>L04</ins>)
- [ ] **Record source, applicability, and expiry for each rule**, and audit the rules regularly. Delete rules that no longer change agent behavior. (<ins>L04</ins>)
- [ ] **Treat instruction files as a cost, not a free good.** L04 cites two studies with different results: an ETH Zurich evaluation found that repository context files did not generally improve task success and raised inference cost by over 20 percent, while a paired study found lower median runtime and output tokens with an `AGENTS.md`, without measuring correctness. Keep human-written requirements minimal and test them against the tasks they are meant to support. (<ins>L04</ins>)

## 4. Environment and initialization

- [ ] **Pin and declare toolchain versions** (*language, linters, scanners*) in files the agent can read. (<ins>L02</ins>)
- [ ] **Provide one init command** that installs or checks dependencies and tools and runs at least one passing test, proving the environment works. (<ins>L06</ins>)
- [ ] **Meet the startup readiness checklist:** a fresh session can start, test, see progress, and pick up the next step without asking a human. (<ins>L06</ins>)
- [ ] **Give the agent the tools it needs under least privilege.** Allow the commands it must run; deny access to secrets mechanically rather than only by instruction. (<ins>L02</ins>)

## 5. Feedback and verification

- [ ] **Provide one canonical verification command**, with tiers if the full run is slow (*for example a fast tier for iteration and a full tier before commit*). (<ins>L02</ins>)
- [ ] **Make the fast tier hermetic:** no network, no secrets, deterministic. An agent must be able to tell "my change broke it" from "the environment is missing". (*Derived from the environment layer in L01 and the runtime feedback in L09; the lectures do not use the term.*)
- [ ] **Use a three-layer termination check:** static analysis, then runtime behavior (*tests, startup*), then system-level confirmation (*end-to-end flow*). Do not proceed to a layer while the previous one fails. (<ins>L09</ins>)
- [ ] **Add an end-to-end layer** for changes that cross component boundaries. Unit tests with mocks miss interface mismatches, state propagation errors, resource leaks, and environment dependencies. (<ins>L10</ins>)
- [ ] **Turn architecture rules into executable checks.** Each check fails with an agent-oriented message: what is wrong, why the rule exists, how to fix it. (<ins>L10</ins>)
- [ ] **Promote recurring review comments into checks.** Each new category of repeated mistake becomes a test or lint rule. (<ins>L10</ins>, <ins>L12</ins>)
- [ ] **Separate the maker from the checker.** The agent that wrote the change does not decide that it is done; an independent check (*script, test suite, or a reviewer session with fresh context*) does. (<ins>L09</ins>, <ins>L13</ins>)

## 6. Scope control

- [ ] **Enforce WIP=1:** one active task at a time, finished and verified before the next starts. No "while I'm here" refactoring before the core change passes. (<ins>L07</ins>, <ins>L09</ins>)
- [ ] **Keep a machine-readable feature list.** Each entry holds a behavior, a verification command, and a state (`not_started`, `active`, `blocked`, `passing`). (<ins>L08</ins>)
- [ ] **Gate the `passing` state on the verification command**, not on the agent's judgment. (<ins>L08</ins>)
- [ ] **Size each entry to fit one session.** (<ins>L08</ins>)
- [ ] **Write a task contract before coding:** goal, done-when commands, files in scope, files that must not change, stop conditions. (<ins>L07</ins>, <ins>L11</ins>, <ins>L13</ins>)

## 7. Continuity across sessions

- [ ] **Keep a progress file for multi-session work:** current state, last verification result, known issues, next steps. (<ins>L05</ins>)
- [ ] **Keep a decision log:** what was decided, why, which alternative was rejected. (<ins>L05</ins>)
- [ ] **Commit after each verified unit of work** so git history is a usable checkpoint. (<ins>L03</ins>, <ins>L05</ins>)
- [ ] **Document a clock-in and clock-out routine** in the entry file: read progress and decisions, run the check, continue; then update progress, run the check, commit. (<ins>L05</ins>)
- [ ] **Prepare the handoff before context runs out**; the lecture suggests starting when a task needs more than about 60 percent of the window. (<ins>L05</ins>)

## 8. Observability

- [ ] **Expose runtime signals the agent can read:** startup and readiness state, health checks, errors with full context. (<ins>L09</ins>, <ins>L11</ins>)
- [ ] **Make test and check output compact and machine-readable**, so the first actionable failure is easy to find. (<ins>L11</ins>)
- [ ] **Keep process artifacts:** the task contract and an evaluator rubric with explicit dimensions, so reviews cite evidence instead of impressions. (<ins>L11</ins>)

## 9. Clean state at session end

- [ ] **Define done as task verified plus clean state:** build passes, all tests pass, progress recorded, no temporary artifacts or debug code, standard startup path works. (<ins>L12</ins>)
- [ ] **Put the session exit checklist in the entry file.** (<ins>L12</ins>)
- [ ] **Automate the clean-state scan** and make it idempotent. (<ins>L12</ins>)
- [ ] **Track module quality** in a short quality document so sessions know where the weak areas are. (<ins>L12</ins>)
- [ ] **Run a periodic cleanup pass** for accumulated drift, separate from feature work. (<ins>L12</ins>)
- [ ] **Simplify the harness periodically.** Disable one component, rerun the benchmark tasks, and remove it if results do not degrade. (<ins>L12</ins>)

## 10. Loops (*only after sections 1 to 9 are in place*)

- [ ] **Start with a goal loop:** goal, verification method, machine-checkable stop condition, plus a turn limit and a no-progress limit. (<ins>L13</ins>)
- [ ] **Give every loop an external state file** that it reads at the start of a round and updates at the end. (<ins>L13</ins>)
- [ ] **Use worktree isolation** when more than one agent runs in parallel. (<ins>L13</ins>)
- [ ] **Keep maker and checker separate** inside the loop. (<ins>L13</ins>)
- [ ] **Watch the four silent costs:** verification debt, comprehension rot, cognitive surrender, token blowout. Human review bandwidth stays the ceiling. (<ins>L13</ins>, <ins>L14</ins>)
- [ ] **Climb the maturity ladder one level at a time**, starting at level 1 (*goal runner*) or level 2 (*one scheduled task*). (<ins>L13</ins>)

## 11. Graphs (*only if justified*)

- [ ] **Draw a graph only if the work meets at least three of five criteria:** independent work units, real branch or rollback paths, intermediate state worth checkpointing, explicitly verifiable results, coordination benefit larger than coordination cost. Otherwise use a workflow script. (<ins>L14</ins>)
- [ ] **Invest in replayability, observability, and recoverability**, not in topology. (<ins>L14</ins>)

## 12. Measure the harness

- [ ] **Define a fixed benchmark task set** that represents real work in the repo. (<ins>L02</ins>, <ins>L12</ins>)
- [ ] **Record per harness change:** completion rate, retries, defects caught before human review, and time for a new session to reach a working state. (<ins>L05</ins>, <ins>L12</ins>)
- [ ] **Compare before and after every significant harness change**, and keep only the changes that move the numbers. (<ins>L02</ins>, <ins>L12</ins>)

- - -

<p class="made-by">Thanks and credit: <a href="https://github.com/pilinux">Mahir</a></p>
