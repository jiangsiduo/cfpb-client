# CFPB Client

A lightweight Python client for the Consumer Financial Protection Bureau (CFPB) Consumer Complaint Database API.

This package provides simple Python functions for searching and retrieving consumer complaint data from the CFPB API. It is designed to make common API queries easier to use and to return clean pandas DataFrames instead of raw JSON.

## Features

- Search consumer complaints using common filters
- Retrieve a complaint by complaint ID
- Retrieve multiple pages of results
- Return results as pandas DataFrames
- Handle request timeouts and temporary HTTP errors
- Use a small default page size to reduce long-running requests
- Support offline testing with saved API responses

## Installation

During development, the package can be installed from the project directory with:

```bash
uv sync
```

The final package will also be published to PyPI or TestPyPI.

## Quick Start

```python
from cfpb_client import CFPBClient

client = CFPBClient()

df = client.search_complaints(
    state="NY",
    product="Credit card",
)

print(df.head())
```

### Retrieve a complaint by ID

```python
complaint = client.get_complaint(9999984)
print(complaint)
```

### Retrieve multiple pages

```python
df = client.search_all_complaints(
    max_results=100,
    state="NY",
)

print(df.shape)
```

## Main Search Filters

The package currently supports common search filters including:

- company
- product
- issue
- state
- minimum date received
- maximum date received

The package also allows users to control the page size and maximum number of returned results.

## Authentication

The CFPB Consumer Complaint Database API currently does not require an API key.

No passwords, API keys, or other secrets are stored in this repository.

## Timeouts and Page Size

Some API requests can take longer than others. The client therefore uses a request timeout and a relatively small default page size.

The default values are:

```python
timeout=15
page_size=25
max_retries=3
```

These values can be changed when creating the client:

```python
client = CFPBClient(
    timeout=20,
    page_size=50,
)
```

## Related Packages

A related package is [`cfpb-connectors`](https://pypi.org/project/cfpb-connectors/).

`cfpb-connectors` provides tools for connecting to CFPB data sources. This project focuses specifically on the CFPB Consumer Complaint Database REST API and provides a lightweight interface for complaint search, complaint lookup, pagination, error handling, and tidy pandas DataFrame outputs.

This project also emphasizes offline-testable request and response handling using saved API responses.

## Testing

Tests are written with `pytest`.

The API-related tests use saved responses and mocked requests so that the test suite can run quickly without depending on the live CFPB API.

Run the tests with:

```bash
uv run pytest -v
```

## Data Source

The data comes from the CFPB Consumer Complaint Database:

https://www.consumerfinance.gov/data-research/consumer-complaints/

API documentation:

https://cfpb.github.io/ccdb5-api/

## License

This project is released under the MIT License.
