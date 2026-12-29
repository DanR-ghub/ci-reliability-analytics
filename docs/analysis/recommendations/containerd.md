# containerd

Pull request runs of [containerd/containerd](https://github.com/containerd/containerd) from June 1 to December 20, 2026.

## What to do

- **Fix this job first: `E2E / Kubernetes Node`.** It ran again after 162 failures and passed 145 times on the same commit, the last time on December 19.
- **Then fix this job: `Windows Integration (windows-2022, cgroupfs)`.** It ran again after 142 failures and passed 126 times on the same commit, the last time on December 18.
- **Rerun the failed jobs once, automatically.** People typically wait 1.5 hours to rerun. Removing the wait costs about $1.68 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,790 |
| Failed runs | 2,467 |
| Failed runs that were rerun | 696 of 2,467 (28.2%) |
| Turned green after a rerun | 619 of 696 (88.9%, 85.6–91.6%) |
| First rerun succeeded | 512 of 696 (73.6%, 68.0–78.5%) |
| Second rerun succeeded | 87 of 129 (67.4%, 58.9–74.9%) |
| Green after a person reran it | 619 of 696 (88.9%) |
| Typical time to green | 2.4 h |
| Middle half of runs | 53 min – 17.5 h |
| Typical wait before the successful rerun | 1.9 h |
| Typical length of that rerun | 29 min |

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
| `E2E / Kubernetes Node` | 220 of 872 (25.2%) |
| `Windows Integration (windows-2022, cgroupfs)` | 177 of 872 (20.3%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 100 of 872 (11.5%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 93 of 872 (10.7%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 88 of 872 (10.1%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 85 of 872 (9.7%) |
| `VM integration (almalinux-8, systemd, runc)` | 77 of 872 (8.8%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, cgroupfs)` | 75 of 872 (8.6%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, cgroupfs)` | 75 of 872 (8.6%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, systemd)` | 74 of 872 (8.5%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `E2E / Kubernetes Node` | 162 | 145 (90%) |
| `Windows Integration (windows-2022, cgroupfs)` | 142 | 126 (89%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 73 | 67 (92%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 62 | 60 (97%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 64 | 59 (92%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 59 | 53 (90%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, cgroupfs)` | 60 | 53 (88%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04-arm, systemd)` | 53 | 48 (91%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, systemd)` | 54 | 46 (85%) |
| `VM integration (almalinux-8, systemd, runc)` | 52 | 46 (88%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 17.7 |
| Typical wait removed | 1.5 h |
| Extra job hours per week | 71 |
| Extra cost per week | $30 |
| Cost per run, if the failures nobody reran never pass | $1.68 |
| Cost per run, if they pass half as often as the others | $0.74 |
| Cost per run, if they pass as often as the others | $0.47 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
