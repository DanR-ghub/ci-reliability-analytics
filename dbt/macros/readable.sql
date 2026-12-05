{#- Turn a GitHub value such as timed_out into the label the reports show, Timed out. -#}
{% macro readable(column) -%}
    upper({{ column }}[1]) || replace({{ column }}[2:], '_', ' ')
{%- endmacro %}
