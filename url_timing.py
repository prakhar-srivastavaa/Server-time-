#!/usr/bin/env python3
import argparse
import socket
import ssl
import time
from urllib.parse import urlsplit


def measure(url: str, timeout: float) -> None:
    started = time.perf_counter()
    parts = urlsplit(url)

    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("Provide a complete http:// or https:// URL.")
    if parts.username or parts.password:
        raise ValueError("URLs containing usernames or passwords are not supported.")

    host = parts.hostname
    port = parts.port or (443 if parts.scheme == "https" else 80)

    # Resolve the hostname.
    dns_started = time.perf_counter()
    addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    dns_seconds = time.perf_counter() - dns_started

    # Try the resolved addresses until one connects.
    tcp_started = time.perf_counter()
    sock = None
    last_error = None
    for family, socktype, proto, _, address in addresses:
        candidate = socket.socket(family, socktype, proto)
        candidate.settimeout(timeout)
        try:
            candidate.connect(address)
            sock = candidate
            break
        except OSError as exc:
            last_error = exc
            candidate.close()

    tcp_seconds = time.perf_counter() - tcp_started
    if sock is None:
        raise OSError(f"Could not connect to {host}:{port}: {last_error}")

    tls_seconds = None
    if parts.scheme == "https":
        context = ssl.create_default_context()
        context.set_alpn_protocols(["http/1.1"])
        tls_started = time.perf_counter()
        sock = context.wrap_socket(sock, server_hostname=host)
        tls_seconds = time.perf_counter() - tls_started

    path = parts.path or "/"
    if parts.query:
        path += "?" + parts.query

    host_header = host
    if ":" in host:  # IPv6 Host header
        host_header = f"[{host}]"
    if port != (443 if parts.scheme == "https" else 80):
        host_header += f":{port}"

    request = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host_header}\r\n"
        "User-Agent: python-url-timing/1.0\r\n"
        "Accept: */*\r\n"
        "Connection: close\r\n\r\n"
    ).encode("ascii")

    sock.sendall(request)
    request_sent = time.perf_counter()

    response = bytearray()
    first_byte_seconds = None
    header_end = -1

    try:
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            if first_byte_seconds is None:
                first_byte_seconds = time.perf_counter() - request_sent
            response.extend(chunk)
            if header_end < 0:
                header_end = response.find(b"\r\n\r\n")
    finally:
        sock.close()

    total_seconds = time.perf_counter() - started

    if header_end < 0:
        raise RuntimeError("The server closed the connection before sending complete headers.")

    header = bytes(response[:header_end]).decode("iso-8859-1", errors="replace")
    status_line = header.splitlines()[0] if header else "(no status line)"
    body_bytes = len(response) - (header_end + 4)
    transfer_seconds = (
        max(0.0, total_seconds - dns_seconds - tcp_seconds - (tls_seconds or 0) - (first_byte_seconds or 0))
    )

    print(f"URL:                 {url}")
    print(f"HTTP status:         {status_line}")
    print(f"DNS lookup:          {dns_seconds * 1000:.2f} ms")
    print(f"TCP connect:         {tcp_seconds * 1000:.2f} ms")
    if tls_seconds is not None:
        print(f"TLS handshake:       {tls_seconds * 1000:.2f} ms")
    print(
        f"Time to first byte:  {first_byte_seconds * 1000:.2f} ms"
        if first_byte_seconds is not None
        else "Time to first byte:  no response"
    )
    print(f"Response body:       {body_bytes:,} bytes")
    print(f"Transfer time*:      {transfer_seconds * 1000:.2f} ms")
    print(f"Total time:          {total_seconds * 1000:.2f} ms")
    print("*Transfer time is an estimate based on total elapsed time.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Measure DNS, TCP, TLS, and HTTP timings.")
    parser.add_argument("url", nargs="?", help="URL to test, such as https://example.com/")
    parser.add_argument("--timeout", type=float, default=20, help="Socket timeout in seconds (default: 20)")
    args = parser.parse_args()

    target = args.url or input("Enter URL: ").strip()
    try:
        measure(target, args.timeout)
    except (ValueError, OSError, RuntimeError, ssl.SSLError) as exc:
        raise SystemExit(f"Error: {exc}")