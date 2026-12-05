{#- dbt writes the database name into every reference. DuckDB names a database after its file, so a view that
    names it stops working when the file is renamed. Without the name, DuckDB looks in the view's own database. -#}
{% macro ref() %}
    {{ return(builtins.ref(*varargs, **kwargs).include(database=False)) }}
{% endmacro %}

{% macro source(source_name, table_name) %}
    {{ return(builtins.source(source_name, table_name).include(database=False)) }}
{% endmacro %}
