import great_expectations as gx
import great_expectations.expectations as gxe

# Connect to your data
context = gx.get_context()

# Create a Snowflake datasource
connection_string = (
    "snowflake://mallikarjunreddy12jan:K2BsD3mXQ5bTg3u"
    "@kcc39523.us-east-1/NYC_TAXI/RAW"
    "?warehouse=TAXI_WH&role=ACCOUNTADMIN"
)

datasource = context.data_sources.add_or_update_sql(
    name="snowflake_raw",
    connection_string=connection_string,
)

# Point to the raw table
data_asset = datasource.add_table_asset(
    name="yellow_taxi_trips",
    table_name="YELLOW_TAXI_TRIPS",
    schema_name="RAW",
)

batch_definition = data_asset.add_batch_definition_whole_table(
    name="full_table"
)

# Create an expectation suite
suite = context.suites.add_or_update(
    gx.ExpectationSuite(name="taxi_raw_checks")
)

# Define expectations (data quality rules)
suite.add_expectation(gxe.ExpectColumnValuesToNotBeNull(column="TPEP_PICKUP_DATETIME"))
suite.add_expectation(gxe.ExpectColumnValuesToNotBeNull(column="TPEP_DROPOFF_DATETIME"))
suite.add_expectation(gxe.ExpectColumnValuesToNotBeNull(column="FARE_AMOUNT"))
suite.add_expectation(gxe.ExpectColumnValuesToBeBetween(column="FARE_AMOUNT", min_value=0))
suite.add_expectation(gxe.ExpectColumnValuesToBeBetween(column="TRIP_DISTANCE", min_value=0))
suite.add_expectation(gxe.ExpectColumnValuesToBeBetween(column="PASSENGER_COUNT", min_value=0, max_value=9))
suite.add_expectation(gxe.ExpectColumnValuesToBeInSet(column="PAYMENT_TYPE", value_set=[1, 2, 3, 4, 5, 6]))
suite.add_expectation(gxe.ExpectTableRowCountToBeBetween(min_value=1))

# Run validation
validation_definition = context.validation_definitions.add_or_update(
    gx.ValidationDefinition(
        name="validate_raw_taxi",
        data=batch_definition,
        suite=suite,
    )
)

result = validation_definition.run()

# Print results
print("\n===== VALIDATION RESULTS =====\n")
print(f"Success: {result.success}")
print(f"\nResults per check:")
for r in result.results:
    status = "PASS" if r.success else "FAIL"
    exp_type = r.expectation_config.type
    unexpected = r.result.get("unexpected_count", "N/A")
    print(f"  [{status}] {exp_type} - unexpected: {unexpected}")