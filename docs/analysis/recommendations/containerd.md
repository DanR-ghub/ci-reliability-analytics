# containerd

Pull request runs of [containerd/containerd](https://github.com/containerd/containerd) from June 1 to November 29, 2026.

## What to do

- **Fix this job first: `E2E / Kubernetes Node`.** It ran again after 133 failures and passed 121 times on the same commit, the last time on November 27.
- **Then fix this job: `Windows Integration (windows-2022, cgroupfs)`.** It ran again after 124 failures and passed 112 times on the same commit, the last time on November 28.
- **Rerun the failed jobs once, automatically.** People typically wait 1.5 hours to rerun. Removing the wait costs about $1.80 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,320 |
| Failed runs | 2,208 |
| Failed runs that were rerun | 590 of 2,208 (26.7%) |
| Turned green after a rerun | 528 of 590 (89.5%, 86.8–91.7%) |
| First rerun succeeded | 444 of 590 (75.3%, 71.6–78.6%) |
| Second rerun succeeded | 71 of 103 (68.9%, 59.4–77.1%) |
| Green after a person reran it | 528 of 590 (89.5%) |
| Typical time to green | 2.4 h |
| Middle half of runs | 54 min – 17.0 h |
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
| `E2E / Kubernetes Node` | 179 of 728 (24.6%) |
| `Windows Integration (windows-2022, cgroupfs)` | 151 of 728 (20.7%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 85 of 728 (11.7%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 83 of 728 (11.4%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 81 of 728 (11.1%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 75 of 728 (10.3%) |
| `VM integration (almalinux-8, systemd, runc)` | 71 of 728 (9.8%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, systemd)` | 67 of 728 (9.2%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, cgroupfs)` | 65 of 728 (8.9%) |
| `VM integration (almalinux-9, cgroupfs, runc)` | 60 of 728 (8.2%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `E2E / Kubernetes Node` | 133 | 121 (91%) |
| `Windows Integration (windows-2022, cgroupfs)` | 124 | 112 (90%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 60 | 58 (97%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 61 | 55 (90%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 54 | 49 (91%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 51 | 45 (88%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, systemd)` | 49 | 44 (90%) |
| `VM integration (almalinux-8, systemd, runc)` | 49 | 44 (90%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, cgroupfs)` | 41 | 37 (90%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, cgroupfs)` | 39 | 35 (90%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 17.1 |
| Typical wait removed | 1.5 h |
| Extra job hours per week | 74 |
| Extra cost per week | $31 |
| Cost per run, if the failures nobody reran never pass | $1.80 |
| Cost per run, if they pass half as often as the others | $0.76 |
| Cost per run, if they pass as often as the others | $0.48 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
