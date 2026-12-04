# containerd

Pull request runs of [containerd/containerd](https://github.com/containerd/containerd) from the 8 weeks before November 23, 2026.

## What to do

- **Fix this job first: `E2E / Kubernetes Node`.** It ran again after 70 failures and passed 59 times on the same commit.
- **Rerun the failed jobs once, automatically.** People typically wait 1.1 hours to rerun. Removing the wait costs about $1.36 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 1,076 |
| Failed runs | 699 |
| Failed runs that were rerun | 194 of 699 (27.8%) |
| Turned green after a rerun | 161 of 194 (83.0%, 77.1–87.6%) |
| First rerun succeeded | 135 of 194 (69.6%, 62.8–75.6%) |
| Second rerun succeeded | 21 of 36 (58.3%, 42.2–72.9%) |
| Green after a person reran it | 161 of 194 (83.0%) |
| Typical time to green | 1.9 h |
| Middle half of runs | 56 min – 20.2 h |
| Typical wait before the successful rerun | 1.5 h |
| Typical length of that rerun | 29 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 247 |
| Job hours at GitHub prices | 236 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $95 |
| Cost per run that turned green | $0.59 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `E2E / Kubernetes Node` | 100 of 246 (40.7%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, systemd)` | 38 of 246 (15.4%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, cgroupfs)` | 37 of 246 (15.0%) |
| `Windows Integration (windows-2022, cgroupfs)` | 35 of 246 (14.2%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 34 of 246 (13.8%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 31 of 246 (12.6%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 27 of 246 (11.0%) |
| `VM integration (almalinux-9, cgroupfs, runc)` | 26 of 246 (10.6%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 21 of 246 (8.5%) |
| `VM integration (almalinux-8, systemd, runc)` | 20 of 246 (8.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `E2E / Kubernetes Node` | 70 | 59 (84%) |
| `Windows Integration (windows-2022, cgroupfs)` | 30 | 24 (80%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, cgroupfs)` | 27 | 23 (85%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, systemd)` | 26 | 21 (81%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 23 | 20 (87%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 20 | 17 (85%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 18 | 15 (83%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 15 | 15 (100%) |
| `VM integration (almalinux-8, systemd, runc)` | 15 | 14 (93%) |
| `VM integration (almalinux-9, cgroupfs, runc)` | 18 | 14 (78%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 16.9 |
| Typical wait removed | 1.1 h |
| Extra job hours per week | 57 |
| Extra cost per week | $23 |
| Cost per run, if the failures nobody reran never pass | $1.36 |
| Cost per run, if they pass half as often as the others | $0.59 |
| Cost per run, if they pass as often as the others | $0.38 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
