SELECT
    payment_type_id,
    CASE payment_type_id
        WHEN 1 THEN 'Credit Card'
        WHEN 2 THEN 'Cash'
        WHEN 3 THEN 'No Charge'
        WHEN 4 THEN 'Dispute'
        WHEN 5 THEN 'Unknown'
        WHEN 6 THEN 'Voided Trip'
    END AS payment_type_name
FROM (
    SELECT DISTINCT payment_type_id
    FROM {{ ref('stg_yellow_taxi_trips') }}
)