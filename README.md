# Server TIME

`url_timing.py` is a command-line utility that measures the DNS, TCP, TLS, and HTTP response timing for a website.

## Requirements

- Python 3
- Network access to the target URL

No third-party Python packages are required.

## Setup

Clone the repository and change into the project directory:

```bash
git clone https://github.com/prakhar-srivastavaa/Server-time-.git
cd Server-time-
```

## Run

Pass a complete HTTP or HTTPS URL as the positional argument:

```bash
python3 url_timing.py https://example.com
```

To use a custom connection timeout (in seconds):

```bash
python3 url_timing.py https://example.com --timeout 10
```

You can also run the script without an argument and enter the URL when prompted:

```bash
python3 url_timing.py
```

## Displayed metrics

- **DNS lookup**: Time spent resolving the hostname.
- **TCP connect**: Time spent establishing a TCP connection.
- **TLS handshake**: Time spent completing HTTPS negotiation.
- **Time to first byte**: Time until the first response byte arrives.
- **Response body**: Size of the received HTTP response body.
- **Transfer time**: Estimated time spent receiving the remaining response data.
- **Total time**: Total elapsed time for the measurement.

## Example

```text
$ python3 url_timing.py https://example.com
URL:                 https://example.com
HTTP status:         HTTP/1.1 200 OK
DNS lookup:          18.42 ms
TCP connect:         41.20 ms
TLS handshake:       68.11 ms
Time to first byte:  90.35 ms
Response body:       1,258 bytes
Transfer time*:      1.16 ms
Total time:          219.24 ms
*Transfer time is an estimate based on total elapsed time.
```

## Notes

- Only `http://` and `https://` URLs are supported.
- URLs containing usernames or passwords are rejected.
- The script does not store results or send measurements to a server.
