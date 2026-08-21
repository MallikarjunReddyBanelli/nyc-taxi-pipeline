SELECT
    rate_code_id,
    CASE rate_code_id
        WHEN 1 THEN 'Standard Rate'
        WHEN 2 THEN 'JFK'
        WHEN 3 THEN 'Newark'
        WHEN 4 THEN 'Nassau/Westchester'
        WHEN 5 THEN 'Negotiated Fare'
        WHEN 6 THEN 'Group Ride'
    END AS rate_code_name
FROM (
    SELECT DISTINCT rate_code_id
    FROM {{ ref('stg_yellow_taxi_trips') }}
    WHERE rate_code_id IS NOT NULL
)