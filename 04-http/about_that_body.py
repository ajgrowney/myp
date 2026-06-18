"""
About that body...
    well, we need to know how many more bytes to expect
How HTTP tells us how many bytes to expect:
    1. Content-Length: <number of bytes>
    2. Transfer-Encoding: chunked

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
    return field_name, field_value

def set_request_settings(field_name: bytes, field_value: bytes) -> None:
    if field_name == b"Content-Length" or field_name == b"content-length":
        return "content_length", int(field_value)
    elif field_name == b"Transfer-Encoding" and field_value == b"chunked":
        return "chunked", None
    else:
        return None, None

def read_body(settings) -> bool:
    if settings.get("content_length") is not None:
        return settings["content_length"] > 0
    elif settings.get("chunked"):
        pass
    else:
        return False


def is_http(byte_reader: callable, max_bytes: int = 1024) -> bool:
    """
    Read bytes from the reader and check if they follow the HTTP spec.
    """
    state = http_state_machine.start_line
    bytes_read = 0
    buffer = b""
    http_version = None
    settings = {}
    body_bytes = b""

    while bytes_read < max_bytes:
        if state == http_state_machine.done:
            return http_version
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
                    print(f"settings: {settings} [{read_body(settings)}]")
                    state = http_state_machine.body if read_body(settings) else http_state_machine.done
                    continue
                elif crlf_pos > 0:
                    field_line, buffer = buffer.split(CR + LF, 1)
                    field_name, field_value = is_valid_field_line(field_line)
                    setting_name, setting_value = set_request_settings(field_name, field_value)
                    if setting_name:
                        settings[setting_name] = setting_value
                    if is_valid_field_line(field_line):
                        state = http_state_machine.headers
                    else:
                        return False
                else:
                    # Not enough data in the buffer, next chunk
                    break
            elif state == http_state_machine.body:
                if settings.get("content_length"):
                    if len(body_bytes) <= settings["content_length"]:
                        body_bytes += buffer
                        buffer = b""
                    else:
                        body_bytes += buffer[:settings["content_length"]]
                        buffer = buffer[settings["content_length"]:]
                        state = http_state_machine.done
                elif settings.get("chunked"):
                    pass
                else:
                    # No way to know when the body ends
                    return False

                return http_version
            elif state == http_state_machine.done:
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
