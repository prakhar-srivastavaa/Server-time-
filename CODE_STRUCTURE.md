# Code Structure

## Repository layout

```text
Server-time-/
├── README.md
├── CODE_STRUCTURE.md
└── url_timing.py
```

## `url_timing.py`

The script is a standalone Python command-line tool and consists of one module with two main parts.

### Imports

The module uses only Python standard-library packages:

- `argparse` for command-line argument parsing
- `socket` for DNS resolution and TCP connections
- `ssl` for HTTPS/TLS connections
- `time` for elapsed-time measurements
- `urllib.parse.urlsplit` for parsing URLs

### `measure(url, timeout)`

The `measure` function performs the complete timing operation:

1. Records the start time.
2. Parses and validates the URL.
3. Resolves the hostname with `socket.getaddrinfo`.
4. Measures DNS lookup time.
5. Tries resolved network addresses and establishes a TCP connection.
6. Measures TCP connection time.
7. Creates an SSL context and wraps the socket for HTTPS.
8. Measures TLS handshake time.
9. Builds and sends a raw HTTP/1.1 `GET` request.
10. Reads the response and detects the first response byte.
11. Calculates transfer and total elapsed time.
12. Prints timing and response details.

### Error handling

The script validates URLs and rejects:

- URLs without `http://` or `https://`
- URLs without a hostname
- URLs containing usernames or passwords

It also reports connection failures, incomplete HTTP responses, and SSL errors through the command-line entry point.

### Command-line entry point

The `if __name__ == "__main__"` block:

1. Defines the optional `url` positional argument.
2. Defines the `--timeout` option with a default of 20 seconds.
3. Prompts for a URL when no URL is supplied.
4. Calls `measure`.
5. Converts expected runtime errors into concise error messages.
