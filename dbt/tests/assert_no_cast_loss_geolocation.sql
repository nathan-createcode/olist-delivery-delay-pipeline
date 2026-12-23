select geolocation_sk
from {{ ref('stg_olist__geolocation') }}
where geolocation_lat is null
   or geolocation_lng is null