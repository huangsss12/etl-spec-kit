param(
    [string]$Package = "examples/store-daily-net-sales"
)

python (Join-Path $PSScriptRoot "validate_etl.py") $Package
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
