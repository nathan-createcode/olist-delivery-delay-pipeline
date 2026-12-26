{% test not_empty_string(model, column_name) %}

select *
from {{ model }}
where btrim({{ column_name }}, E' \t\r\n') = ''

{% endtest %}