# PyTorch (Meta)

Pull request runs of [pytorch/pytorch](https://github.com/pytorch/pytorch) from July 27 to September 20, 2026.

The numbers cover a random sample of 10,000 of the 31,902 runs. PyTorch is not updated every week, because GitHub lists none of its runs for some weeks.

## What to do

The data is not enough for a recommendation.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 10,000 |
| Failed runs | 1,087 |
| Failed runs that were rerun | 146 of 1,087 (13.4%) |
| Turned green after a rerun | 44 of 146 (30.1%, 23.3–38.0%) |
| First rerun succeeded | 43 of 146 (29.5%, 22.7–37.3%) |
| Second rerun succeeded | 0 of 6 |
| Green after a person reran it | 10 of 17 |
| Green after a bot reran it | 34 of 129 (26.4%) |
| Typical time to green | 41 min |
| Middle half of runs | 25 min – 59 min |
| Typical wait before the successful rerun | under 1 min |
| Typical length of that rerun | 33 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 153 |
| Job hours at GitHub prices | 4 |
| Job hours on the project's own machines | 854 |
| Estimated cost | $1.50 |
| Cost per run that turned green | $0.03 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `linux-jammy-cuda13.2-cudnn9-py3.10-clang20 / build` | 62 of 147 (42.2%) |
| `linux-jammy-cuda13.0-cudnn9-py3.10-clang20 / build` | 59 of 147 (40.1%) |
| `linux-noble-xpu-n-py3.10 / build` | 30 of 147 (20.4%) |
| `linux-jammy-rocm-py3.10 / build` | 26 of 147 (17.7%) |
| `linux-jammy-py3.10-gcc11-mobile-lightweight-dispatch-build / build` | 22 of 147 (15.0%) |
| `linux-jammy-py3.10-gcc11-no-ops / build` | 22 of 147 (15.0%) |
| `dynamo-cpython-build / build` | 21 of 147 (14.3%) |
| `linux-jammy-py3.14-clang21 / build` | 20 of 147 (13.6%) |
| `linux-jammy-py3.10-clang21 / build` | 19 of 147 (12.9%) |
| `linux-jammy-py3.10-gcc11 / build` | 19 of 147 (12.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `linux-jammy-py3.10-gcc11-mobile-lightweight-dispatch-build / build` | 13 | 6 (46%) |
| `linux-jammy-rocm-py3.10 / build` | 16 | 6 (38%) |
| `linux-jammy-py3.14t-clang21 / build` | 12 | 5 (42%) |
| `get-label-type / runner-determinator` | 5 | 4 (80%) |
| `linux-jammy-aarch64-py3.10 / build` | 6 | 4 (67%) |
| `linux-jammy-py3.10-clang21 / build` | 10 | 4 (40%) |
| `linux-jammy-py3.14-clang21 / build` | 11 | 4 (36%) |
| `dynamo-cpython-build / build` | 14 | 3 (21%) |
| `linux-jammy-cuda13.2-cudnn9-py3.10-clang20 / build` | 51 | 3 (6%) |
| `linux-jammy-py3.10-clang21-asan / build` | 9 | 3 (33%) |

## Would automatic reruns pay off?

I did not estimate this, because bots already start most of the reruns.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
