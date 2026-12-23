# containerd

Pull request runs of [containerd/containerd](https://github.com/containerd/containerd) from June 1 to December 13, 2026.

## What to do

- **Fix this job first: `E2E / Kubernetes Node`.** It ran again after 144 failures and passed 130 times on the same commit, the last time on December 9.
- **Then fix this job: `Windows Integration (windows-2022, cgroupfs)`.** It ran again after 131 failures and passed 118 times on the same commit, the last time on December 8.
- **Rerun the failed jobs once, automatically.** People typically wait 1.5 hours to rerun. Removing the wait costs about $1.82 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,576 |
| Failed runs | 2,364 |
| Failed runs that were rerun | 636 of 2,364 (26.9%) |
| Turned green after a rerun | 569 of 636 (89.5%, 86.0–92.2%) |
| First rerun succeeded | 473 of 636 (74.4%, 68.5–79.5%) |
| Second rerun succeeded | 78 of 114 (68.4%, 58.9–76.6%) |
| Green after a person reran it | 569 of 636 (89.5%) |
| Typical time to green | 2.4 h |
| Middle half of runs | 54 min – 16.9 h |
| Typical wait before the successful rerun | 1.9 h |
| Typical length of that rerun | 28 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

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
| `E2E / Kubernetes Node` | 193 of 793 (24.3%) |
| `Windows Integration (windows-2022, cgroupfs)` | 163 of 793 (20.6%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 94 of 793 (11.9%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 90 of 793 (11.3%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 85 of 793 (10.7%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 83 of 793 (10.5%) |
| `VM integration (almalinux-8, systemd, runc)` | 73 of 793 (9.2%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, cgroupfs)` | 71 of 793 (9.0%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, systemd)` | 69 of 793 (8.7%) |
| `VM integration (almalinux-9, cgroupfs, runc)` | 66 of 793 (8.3%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `E2E / Kubernetes Node` | 144 | 130 (90%) |
| `Windows Integration (windows-2022, cgroupfs)` | 131 | 118 (90%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 67 | 61 (91%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 60 | 58 (97%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 61 | 56 (92%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 57 | 51 (89%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, systemd)` | 50 | 45 (90%) |
| `VM integration (almalinux-8, systemd, runc)` | 49 | 44 (90%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, cgroupfs)` | 47 | 41 (87%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, cgroupfs)` | 43 | 39 (91%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 16.9 |
| Typical wait removed | 1.5 h |
| Extra job hours per week | 74 |
| Extra cost per week | $31 |
| Cost per run, if the failures nobody reran never pass | $1.82 |
| Cost per run, if they pass half as often as the others | $0.77 |
| Cost per run, if they pass as often as the others | $0.49 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
