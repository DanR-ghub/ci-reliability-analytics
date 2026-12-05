{% docs repository %}
GitHub repository as owner/name, in lower case.
{% enddocs %}

{% docs workflow_id %}
GitHub ID of the workflow.
{% enddocs %}

{% docs run_id %}
GitHub ID of the workflow run.
{% enddocs %}

{% docs run_attempt %}
Number of the attempt. 1 is the run itself, 2 and higher are reruns.
{% enddocs %}

{% docs job_id %}
GitHub ID of the job.
{% enddocs %}

{% docs job_name %}
Name of the job as GitHub shows it. Empty in the snapshots of the first study, which did not collect job names.
{% enddocs %}

{% docs job_execution_seconds %}
Seconds from the start to the end of the job. Empty when the time cannot be measured, see duration_exclusion.
{% enddocs %}

{% docs median_seconds %}
Median time of the job in seconds, over its runs in reruns of failed runs.
{% enddocs %}
