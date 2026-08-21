SELECT
    pickup_date                     AS trip_date,
    COUNT(*)                        AS total_trips,
    ROUND(SUM(total_amount), 2)     AS total_revenue,
    ROUND(AVG(total_amount), 2)     AS avg_fare,
    ROUND(AVG(trip_distance), 2)    AS avg_distance,
    ROUND(AVG(trip_duration_minutes), 2) AS avg_duration_minutes,
    ROUND(SUM(tip_amount), 2)       AS total_tips,
    ROUND(AVG(tip_amount), 2)       AS avg_tip,
    SUM(passenger_count)            AS total_passengers,

    ROUND(SUM(fare_amount), 2)      AS total_fare_revenue,
    ROUND(SUM(congestion_surcharge), 2) AS total_congestion_surcharges,

    ROUND(AVG(CASE 
        WHEN payment_type_id = 1 AND fare_amount > 0 
        THEN tip_amount / fare_amount 
    END), 4)                        AS avg_tip_rate

FROM {{ ref('fact_trips') }}
GROUP BY 1
ORDER BY 1