{#- Use the schema of each layer as it is (staging, intermediate) instead of prefixing it with the target schema.
    Models without a schema of their own, the marts, go to the target schema, analytics. -#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {{ custom_schema_name | trim if custom_schema_name else target.schema }}
{%- endmacro %}
