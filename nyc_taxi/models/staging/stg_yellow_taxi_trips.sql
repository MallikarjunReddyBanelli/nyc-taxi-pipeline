WITH source AS (
    SELECT * FROM {{ source('raw', 'yellow_taxi_trips') }}
),

cleaned AS (
    SELECT
        VendorID                    AS vendor_id,
        tpep_pickup_datetime        AS pickup_datetime,
        tpep_dropoff_datetime       AS dropoff_datetime,
        passenger_count,
        trip_distance,
        RatecodeID                  AS rate_code_id,
        store_and_fwd_flag,
        PULocationID                AS pickup_location_id,
        DOLocationID                AS dropoff_location_id,
        payment_type                AS payment_type_id,
        fare_amount,
        extra                       AS extra_charges,
        mta_tax,
        tip_amount,
        tolls_amount,
        improvement_surcharge,
        total_amount,
        congestion_surcharge,
        Airport_fee                 AS airport_fee,
        _loaded_at,
        DATEDIFF('minute', tpep_pickup_datetime, tpep_dropoff_datetime) AS trip_duration_minutes

    FROM source

    WHERE tpep_pickup_datetime IS NOT NULL
      AND tpep_dropoff_datetime IS NOT NULL
      AND fare_amount >= 0
      AND trip_distance >= 0
)

SELECT * FROM cleaned