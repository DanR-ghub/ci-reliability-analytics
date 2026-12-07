# containerd

Pull request runs of [containerd/containerd](https://github.com/containerd/containerd) from September 28 to November 29, 2026.

## What to do

- **Fix this job first: `E2E / Kubernetes Node`.** It ran again after 78 failures and passed 67 times on the same commit.
- **Rerun the failed jobs once, automatically.** People typically wait 1.2 hours to rerun. Removing the wait costs about $1.42 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 1,180 |
| Failed runs | 777 |
| Failed runs that were rerun | 219 of 777 (28.2%) |
| Turned green after a rerun | 184 of 219 (84.0%, 78.6–88.3%) |
| First rerun succeeded | 145 of 219 (66.2%, 59.7–72.1%) |
| Second rerun succeeded | 30 of 50 (60.0%, 46.2–72.4%) |
| Green after a person reran it | 184 of 219 (84.0%) |
| Typical time to green | 2.3 h |
| Middle half of runs | 58 min – 20.4 h |
| Typical wait before the successful rerun | 1.9 h |
| Typical length of that rerun | 29 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 269 |
| Job hours at GitHub prices | 259 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $104 |
| Cost per run that turned green | $0.65 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `E2E / Kubernetes Node` | 117 of 292 (40.1%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, systemd)` | 45 of 292 (15.4%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, cgroupfs)` | 42 of 292 (14.4%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 41 of 292 (14.0%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 40 of 292 (13.7%) |
| `Windows Integration (windows-2022, cgroupfs)` | 40 of 292 (13.7%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 37 of 292 (12.7%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, cgroupfs)` | 26 of 292 (8.9%) |
| `VM integration (almalinux-9, cgroupfs, runc)` | 26 of 292 (8.9%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 21 of 292 (7.2%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `E2E / Kubernetes Node` | 78 | 67 (86%) |
| `Windows Integration (windows-2022, cgroupfs)` | 34 | 28 (82%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, systemd)` | 32 | 27 (84%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, cgroupfs)` | 29 | 26 (90%) |
| `Linux Integration (io.containerd.runc.v2-rs, runc, ubuntu-24.04, cgroupfs)` | 31 | 26 (84%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-22.04, systemd)` | 25 | 22 (88%) |
| `Linux Integration (io.containerd.runc.v2, runc, ubuntu-24.04, systemd)` | 25 | 22 (88%) |
| `VM integration (almalinux-8, cgroupfs, runc)` | 15 | 15 (100%) |
| `VM integration (almalinux-8, systemd, runc)` | 16 | 15 (94%) |
| `VM integration (almalinux-9, cgroupfs, runc)` | 18 | 14 (78%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 16.1 |
| Typical wait removed | 1.2 h |
| Extra job hours per week | 57 |
| Extra cost per week | $23 |
| Cost per run, if the failures nobody reran never pass | $1.42 |
| Cost per run, if they pass half as often as the others | $0.63 |
| Cost per run, if they pass as often as the others | $0.40 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
