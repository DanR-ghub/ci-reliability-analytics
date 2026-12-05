# PyTorch (Meta)

Pull request runs of [pytorch/pytorch](https://github.com/pytorch/pytorch) from July 27 to September 20, 2026.

The numbers cover a random sample of 10,000 of the 31,902 runs. PyTorch is not updated every week, because GitHub lists none of its runs for some weeks.

## What to do

- **Limit the reruns that bots start.** 47 of 700 runs turned green after a bot reran them.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 10,000 |
| Failed runs | 1,658 |
| Failed runs that were rerun | 717 of 1,658 (43.2%) |
| Turned green after a rerun | 57 of 717 (7.9%, 6.2–10.2%) |
| First rerun succeeded | 45 of 717 (6.3%, 4.7–8.3%) |
| Second rerun succeeded | 11 of 36 (30.6%, 18.0–46.9%) |
| Green after a person reran it | 10 of 17 |
| Green after a bot reran it | 47 of 700 (6.7%) |
| Typical time to green | 50 min |
| Middle half of runs | 28 min – 1.3 h |
| Typical wait before the successful rerun | under 1 min |
| Typical length of that rerun | 46 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 757 |
| Job hours at GitHub prices | 6 |
| Job hours on the project's own machines | 1,700 |
| Estimated cost | $9.04 |
| Cost per run that turned green | $0.16 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `linux-jammy-cuda13.2-cudnn9-py3.10-clang20 / build` | 62 of 154 (40.3%) |
| `linux-jammy-cuda13.0-cudnn9-py3.10-clang20 / build` | 59 of 154 (38.3%) |
| `linux-noble-xpu-n-py3.10 / build` | 30 of 154 (19.5%) |
| `linux-jammy-rocm-py3.10 / build` | 26 of 154 (16.9%) |
| `linux-jammy-py3.10-gcc11-mobile-lightweight-dispatch-build / build` | 22 of 154 (14.3%) |
| `linux-jammy-py3.10-gcc11-no-ops / build` | 22 of 154 (14.3%) |
| `dynamo-cpython-build / build` | 21 of 154 (13.6%) |
| `linux-jammy-py3.14-clang21 / build` | 20 of 154 (13.0%) |
| `linux-jammy-py3.10-clang21 / build` | 19 of 154 (12.3%) |
| `linux-jammy-py3.10-gcc11 / build` | 19 of 154 (12.3%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `linux-jammy-py3.10-gcc11-mobile-lightweight-dispatch-build / build` | 13 | 6 (46%) |
| `linux-jammy-rocm-py3.10 / build` | 16 | 6 (38%) |
| `linux-jammy-py3.14t-clang21 / build` | 12 | 5 (42%) |
| `linux-jammy-aarch64-py3.10 / build` | 6 | 4 (67%) |
| `linux-jammy-py3.10-clang21 / build` | 10 | 4 (40%) |
| `linux-jammy-py3.14-clang21 / build` | 11 | 4 (36%) |
| `dynamo-cpython-build / build` | 14 | 3 (21%) |
| `linux-jammy-cuda13.2-cudnn9-py3.10-clang20 / build` | 51 | 3 (6%) |
| `linux-jammy-py3.10-clang21-asan / build` | 9 | 3 (33%) |
| `linux-jammy-py3.10-clang21-asan / test (default, 5, 18, mt-l-x86iavx512-16-128)` | 3 | 3 (100%) |

## Would automatic reruns pay off?

I did not estimate this, because bots already start most of the reruns.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
