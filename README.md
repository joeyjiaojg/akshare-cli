# AkShare CLI

A command-line interface for the [AkShare](https://github.com/akfamily/akshare) library, making it easy to fetch financial data from the terminal.

## Installation

```bash
pip install -e .
```

## Usage

```bash
akshare-cli --module stock --function stock_zh_a_spot_em --output output.json
```

### Options

- `--module`, `-m`: AkShare module (required)
- `--function`: Function name to call
- `--output`, `-o`: Output file path
- `--fmt`, `-F`: Output format (json or csv, default: json)
- `--verbose`: Enable verbose output
- `--version`: Show version

## Examples

```bash
# Get stock data and save as JSON
akshare-cli -m stock --function stock_zh_a_spot_em -o stocks.json

# Get fund data and save as CSV
akshare-cli -m fund --function fund_open_fund_info_em --fmt csv -o funds.csv

# Print to stdout
akshare-cli -m macro --function macro_china_gdp
```

## Requirements

- Python 3.8+
- akshare
- pandas
- click
