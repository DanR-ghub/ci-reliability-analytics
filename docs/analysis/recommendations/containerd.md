# containerd

Pull request runs of [containerd/containerd](https://github.com/containerd/containerd) from June 1 to December 6, 2026.

## What to do

- **Fix this job first: `E2E / Kubernetes Node`.** It ran again after 138 failures and passed 126 times on the same commit, the last time on December 3.
- **Then fix this job: `Windows Integration (windows-2022, cgroupfs)`.** It ran again after 129 failures and passed 116 times on the same commit, the last time on December 3.
- **Rerun the failed jobs once, automatically.** People typically wait 1.5 hours to rerun. Removing the wait costs about $1.84 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,470 |
| Failed runs | 2,310 |
| Failed runs that were rerun | 613 of 2,310 (26.5%) |
| Turned green after a rerun | 549 of 613 (89.6%, 86.9–91.7%) |
| First rerun succeeded | 457 of 613 (74.6%, 71.0–77.8%) |
| Second rerun succeeded | 75 of 111 (67.6%, 58.4–75.6%) |
| Green after a person reran it | 549 of 613 (89.6%) |
| Typical time to green | 2.4 h |
| Middle half of runs | 54 min – 16.8 h |
| Typical wait before the successful rerun | 1.9 h |
| Typical length of that rerun | 28 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for November 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 157 |
| Job hours at GitHub prices | 143 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $56 |
| Cost per run that turned green | $0.68 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `E2E / Kubernetes Node` | 185 of 766 (24.2%) |
| `Windows Integration (windows-2022, cgroupfs)` | 160 of 766 (20.9%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 91 of 766 (11.9%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 87 of 766 (11.4%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 83 of 766 (10.8%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 80 of 766 (10.4%) |
| `VM integration (almalinux-8, systemd, runc)` | 71 of 766 (9.3%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, cgroupfs)` | 69 of 766 (9.0%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, systemd)` | 68 of 766 (8.9%) |
| `VM integration (almalinux-9, cgroupfs, runc)` | 64 of 766 (8.4%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `E2E / Kubernetes Node` | 138 | 126 (91%) |
| `Windows Integration (windows-2022, cgroupfs)` | 129 | 116 (90%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 65 | 59 (91%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 60 | 58 (97%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 59 | 54 (92%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 55 | 49 (89%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, systemd)` | 50 | 45 (90%) |
| `VM integration (almalinux-8, systemd, runc)` | 49 | 44 (90%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, cgroupfs)` | 42 | 38 (90%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, cgroupfs)` | 41 | 37 (90%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 16.9 |
| Typical wait removed | 1.5 h |
| Extra job hours per week | 75 |
| Extra cost per week | $31 |
| Cost per run, if the failures nobody reran never pass | $1.84 |
| Cost per run, if they pass half as often as the others | $0.77 |
| Cost per run, if they pass as often as the others | $0.49 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
