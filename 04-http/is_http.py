"""
Is it HTTP?

Receive a set of ordered bytes and 
    - if they follow the HTTP spec, print "true" and the HTTP version.
    - else: print "false".

Usage: python is_http.py <host> <port>
"""
from enum import Enum
import socket
import sys

CR = b"\r"
LF = b"\n"

class http_state_machine(Enum):
    start_line = 1,
    headers = 2,
    body = 3,
    done = 4

def is_valid_start_line(line: bytes) -> bool:
    "method SP request-target SP HTTP-version"
    parts = line.split(b" ")
    if len(parts) != 3:
        return False
    method, request_target, http_version = parts
    if method not in [b"GET", b"HEAD", b"POST", b"PUT", b"DELETE", b"CONNECT", b"OPTIONS", b"TRACE", b"PATCH"]:
        return False
    if not request_target.startswith(b"/"):
        return False
    if not http_version.startswith(b"HTTP/"):
        return False
    return http_version

def is_valid_field_line(line: bytes) -> bool:
    """
    field-name ":" OWS field-value OWS
    """
    parts = line.split(b":", 1)
    if len(parts) != 2:
        return False
    field_name, field_value = parts
    if not field_name:
        return False
    return True


def is_http(byte_reader: callable, max_bytes: int = 1024) -> bool:
    """
    Read bytes from the reader and check if they follow the HTTP spec.
    """
    state = http_state_machine.start_line
    bytes_read = 0
    buffer = b""
    http_version = None

    while bytes_read < max_bytes:
        chunk = byte_reader(8)
        if not chunk:
            break
        bytes_read += len(chunk)
        buffer += chunk

        while buffer:
            if state == http_state_machine.start_line:
                # Check if we have a full line
                crlf_pos = buffer.find(CR + LF)
                if crlf_pos >= 0:
                    # We have a full line
                    line, buffer = buffer.split(CR + LF, 1)
                    http_version = is_valid_start_line(line)
                    if http_version:
                        state = http_state_machine.headers
                    else:
                        print(f"Invalid start line: {line}")
                        return False
                else:
                    # Not enough data in the buffer, next chunk
                    break
            elif state == http_state_machine.headers:
                # Check if we have a CRLF
                crlf_pos = buffer.find(CR + LF)
                if crlf_pos == 0:
                    # It's the end of the headers!
                    buffer = buffer[2:]
                    state = http_state_machine.body
                elif crlf_pos > 0:
                    field_line, buffer = buffer.split(CR + LF, 1)
                    if is_valid_field_line(field_line):
                        state = http_state_machine.headers
                    else:
                        print(f"Invalid field line: {field_line}")
                        return False
                else:
                    print(f"Not enough data in the buffer: {buffer}")
                    # Not enough data in the buffer, next chunk
                    break
            elif state == http_state_machine.body:
                # We don't care about the body...yet
                return http_version
            else:
                raise ValueError(f"Unknown state: {state}")

    


if __name__ == "__main__":
    if len(sys.argv) < 3:
        res = is_http(sys.stdin.buffer.read)
        print(f"true: {res}" if res else "false", flush=True)
    else:
        host = sys.argv[1]
        port = int(sys.argv[2])
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind((host, port))
            s.listen()
            while True:
                conn, addr = s.accept()
                with conn:
                    print(f"Connection from {addr}")
                    res = is_http(conn.recv)
                    if res:
                        print(f"true: {res}")
                    else:
                        print("false")
