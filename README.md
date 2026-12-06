# Bulk URL Checker

A fast, concurrent Python CLI tool that checks HTTP status codes and redirect chains for a list of URLs. Perfect for site migrations, broken link audits, and redirect validation.

## Features

- Concurrent checking with configurable workers
- Full redirect chain tracking
- CSV export for reporting
- Single URL or bulk file input
- Timeout handling and error reporting

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Check a single URL
python bulk_url_checker.py https://example.com

# Check URLs from a file
python bulk_url_checker.py urls.txt

# Export results to CSV
python bulk_url_checker.py urls.txt -o results.csv

# Custom concurrency and timeout
python bulk_url_checker.py urls.txt -w 20 -t 15
```

## Input File Format

```
https://example.com
https://example.com/old-page
https://example.com/another-page
```

## Example Output

```
  Checking 3 URL(s) with 10 workers...

  [+] 200  https://example.com
  [>] 301  https://example.com/old-page  ->  https://example.com/new-page
  [!] 404  https://example.com/deleted-page

  Done: 2 OK, 1 errors/issues out of 3 URLs
```

## License

MIT
