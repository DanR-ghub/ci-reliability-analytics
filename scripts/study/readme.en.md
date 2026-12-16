| {{ interval(people_low, people_high, 0) }} | {{ fastest.minutes_to_green|dur }} to {{ slowest[-1].minutes_to_green|dur }} | {{ total_cost|usd(0) }} |
| --- | --- | --- |
| of rerun failures turned green in the {{ people_projects|words }} projects where people start most reruns | is the typical time from a failed run to a green one, depending on the project | is the list price of one month of reruns in {{ priced_projects|words }} projects, not counting their own machines |

These numbers cover the runs from {{ days(P.vscode.first_day, last_day) }}. Angular and Netty start on {{ P.angular.first_day|day }}. The cost covers {{ cost_month|long_month }}, the last complete month of the data. PyTorch has no cost, because its sample ends on {{ P.pytorch.last_day|day }}. The reports and these numbers get a new week every Monday.
