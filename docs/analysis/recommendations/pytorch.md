# PyTorch (Meta)

Pull request runs of [pytorch/pytorch](https://github.com/pytorch/pytorch) from June 1 to September 20, 2026.

The numbers cover a random sample of 16,186 of the 51,636 runs. PyTorch is not updated every week, because GitHub lists none of its runs for some weeks.

## What to do

- **Let bots rerun tests, but not builds.** 65 of 93 bot reruns succeeded after a failed test, but only 34 of 222 after a failed build. The build reruns that failed again took 292 job hours.
- **Start with this job: `linux-jammy-py3.10-clang21-asan / test (default, mt-l-x86iavx512-16-128) (all shards)`.** It had 11 of the 68 random failures in the four weeks to September 20.

`linux-jammy-py3.10-gcc11 / test (distributed, mt-l-x86iamx-8-64)` failed at random 118 times, but only 3 times in the last four weeks of the data, the last time on August 25. It may be fixed, renamed, or removed, so I give no recommendation for it.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 16,186 |
| Failed runs | 2,327 |
| Failed runs that were rerun | 429 of 2,327 (18.4%) |
| Turned green after a rerun | 146 of 429 (34.0%, 23.8–46.0%) |
| First rerun succeeded | 130 of 429 (30.3%, 22.5–39.5%) |
| Second rerun succeeded | 12 of 42 (28.6%, 10.7–57.2%) |
| Green after a person reran it | 30 of 60 (50.0%) |
| Green after a bot reran it | 116 of 369 (31.4%) |
| Typical time to green | 47 min |
| Middle half of runs | 26 min – 2.4 h |
| Typical wait before the successful rerun | under 1 min |
| Typical length of that rerun | 36 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

## What do reruns cost?

The costs cover November 2026, the last complete month of the data, in every project. The data of this project ends on September 20, so it has no costs.

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `linux-jammy-cuda13.2-cudnn9-py3.10-clang20 / build` | 63 of 472 (13.3%) |
| `linux-jammy-cuda13.0-cudnn9-py3.10-clang20 / build` | 60 of 472 (12.7%) |
| `linux-jammy-aarch64-py3.10 / build-osdc` | 53 of 472 (11.2%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 6, 8, mt-l-x86iamx-8-64)` | 49 of 472 (10.4%) |
| `linux-docs / build-docs-python-false` | 47 of 472 (10.0%) |
| `linux-docs / build-docs-cpp-false` | 45 of 472 (9.5%) |
| `linux-jammy-rocm-py3.10 / build` | 41 of 472 (8.7%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 1, 8, mt-l-x86iamx-8-64)` | 39 of 472 (8.3%) |
| `linux-noble-xpu-n-py3.10 / build` | 39 of 472 (8.3%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 5, 8, mt-l-x86iamx-8-64)` | 38 of 472 (8.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `linux-jammy-py3.10-gcc11 / test (distributed, 6, 8, mt-l-x86iamx-8-64)` | 30 | 24 (80%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 1, 8, mt-l-x86iamx-8-64)` | 23 | 17 (74%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 5, 8, mt-l-x86iamx-8-64)` | 22 | 17 (77%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 3, 8, mt-l-x86iamx-8-64)` | 17 | 14 (82%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 4, 8, mt-l-x86iamx-8-64)` | 19 | 13 (68%) |
| `linux-jammy-rocm-py3.10 / build-osdc` | 20 | 13 (65%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 8, 8, mt-l-x86iamx-8-64)` | 15 | 12 (80%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 2, 8, mt-l-x86iamx-8-64)` | 16 | 11 (69%) |
| `linux-jammy-rocm-py3.10 / build` | 29 | 11 (38%) |
| `linux-jammy-py3.10-gcc11 / test (distributed, 7, 8, mt-l-x86iamx-8-64)` | 16 | 10 (62%) |

## Would automatic reruns pay off?

I did not estimate this, because bots already start most of the reruns.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
