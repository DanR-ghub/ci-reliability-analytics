# containerd

Pull request runs of [containerd/containerd](https://github.com/containerd/containerd) from June 1 to November 22, 2026.

## What to do

- **Fix this job first: `E2E / Kubernetes Node`.** It ran again after 125 failures and passed 113 times on the same commit.
- **Rerun the failed jobs once, automatically.** People typically wait 1.5 hours to rerun. Removing the wait costs about $1.79 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,216 |
| Failed runs | 2,130 |
| Failed runs that were rerun | 565 of 2,130 (26.5%) |
| Turned green after a rerun | 505 of 565 (89.4%, 86.6–91.7%) |
| First rerun succeeded | 434 of 565 (76.8%, 73.2–80.1%) |
| Second rerun succeeded | 62 of 89 (69.7%, 59.5–78.2%) |
| Green after a person reran it | 505 of 565 (89.4%) |
| Typical time to green | 2.3 h |
| Middle half of runs | 53 min – 17.0 h |
| Typical wait before the successful rerun | 1.9 h |
| Typical length of that rerun | 28 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for October 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 112 |
| Job hours at GitHub prices | 116 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $48 |
| Cost per run that turned green | $0.61 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `E2E / Kubernetes Node` | 162 of 682 (23.8%) |
| `Windows Integration (windows-2022, cgroupfs)` | 146 of 682 (21.4%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 83 of 682 (12.2%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 79 of 682 (11.6%) |
| `VM integration (almalinux-8, systemd, runc)` | 70 of 682 (10.3%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 68 of 682 (10.0%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 68 of 682 (10.0%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, systemd)` | 64 of 682 (9.4%) |
| `VM integration (almalinux-9, cgroupfs, runc)` | 60 of 682 (8.8%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, cgroupfs)` | 57 of 682 (8.4%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `E2E / Kubernetes Node` | 125 | 113 (90%) |
| `Windows Integration (windows-2022, cgroupfs)` | 120 | 108 (90%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 60 | 58 (97%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 56 | 50 (89%) |
| `VM integration (almalinux-8, systemd, runc)` | 48 | 43 (90%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 47 | 42 (89%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, systemd)` | 46 | 41 (89%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 45 | 39 (87%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, cgroupfs)` | 40 | 36 (90%) |
| `VM integration (almalinux-9, cgroupfs, runc)` | 40 | 35 (88%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 17.4 |
| Typical wait removed | 1.5 h |
| Extra job hours per week | 74 |
| Extra cost per week | $31 |
| Cost per run, if the failures nobody reran never pass | $1.79 |
| Cost per run, if they pass half as often as the others | $0.75 |
| Cost per run, if they pass as often as the others | $0.48 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
