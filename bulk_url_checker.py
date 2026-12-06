#!/usr/bin/env python3
"""Check HTTP status codes and redirects for a list of URLs."""

import sys
import csv
import argparse
import concurrent.futures
from urllib.parse import urlparse

import requests


def check_url(url: str, timeout: int = 10) -> dict:
    if not url.startswith("http"):
        url = f"https://{url}"
    try:
        resp = requests.head(
            url,
            allow_redirects=True,
            timeout=timeout,
            headers={"User-Agent": "Bulk-URL-Checker/1.0"},
        )
        redirect_chain = []
        if resp.history:
            redirect_chain = [
                {"url": r.url, "status": r.status_code}
                for r in resp.history
            ]

        return {
            "url": url,
            "final_url": resp.url,
            "status_code": resp.status_code,
            "redirected": bool(resp.history),
            "redirect_count": len(resp.history),
            "redirect_chain": redirect_chain,
            "content_type": resp.headers.get("Content-Type", ""),
            "error": None,
        }
    except requests.exceptions.Timeout:
        return {"url": url, "status_code": None, "error": "Timeout"}
    except requests.exceptions.ConnectionError:
        return {"url": url, "status_code": None, "error": "Connection failed"}
    except requests.exceptions.RequestException as e:
        return {"url": url, "status_code": None, "error": str(e)}


def print_result(result: dict) -> None:
    status = result["status_code"] or "ERR"

    if result["error"]:
        icon = "X"
    elif result["status_code"] and result["status_code"] < 300:
        icon = "+"
    elif result["status_code"] and result["status_code"] < 400:
        icon = ">"
    else:
        icon = "!"

    line = f"  [{icon}] {status:>3}  {result['url']}"

    if result.get("redirected"):
        line += f"  ->  {result['final_url']}"
    if result.get("error"):
        line += f"  ({result['error']})"

    print(line)


def main():
    parser = argparse.ArgumentParser(description="Bulk check HTTP status codes")
    parser.add_argument("input", help="File with one URL per line, or a single URL")
    parser.add_argument("-o", "--output", help="Save results to CSV")
    parser.add_argument("-w", "--workers", type=int, default=10, help="Concurrent workers (default: 10)")
    parser.add_argument("-t", "--timeout", type=int, default=10, help="Timeout per request in seconds")
    args = parser.parse_args()

    if args.input.startswith("http") or "." in args.input and "/" not in args.input.split(".")[0]:
        urls = [args.input]
    else:
        with open(args.input) as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    print(f"\n  Checking {len(urls)} URL(s) with {args.workers} workers...\n")

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(check_url, url, args.timeout): url for url in urls}
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)
            print_result(result)

    ok = sum(1 for r in results if r["status_code"] and r["status_code"] < 400)
    err = len(results) - ok
    print(f"\n  Done: {ok} OK, {err} errors/issues out of {len(results)} URLs\n")

    if args.output:
        with open(args.output, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["url", "status_code", "final_url", "redirected", "error"])
            writer.writeheader()
            for r in results:
                writer.writerow({
                    "url": r["url"],
                    "status_code": r.get("status_code", ""),
                    "final_url": r.get("final_url", ""),
                    "redirected": r.get("redirected", False),
                    "error": r.get("error", ""),
                })
        print(f"  Results saved to {args.output}\n")


if __name__ == "__main__":
    main()
