"""
Those pesky carriage returns

Usage: python crlf_reader.py <host> <port>
"""
"""
Reading until you see the `n`th new-line character

Usage: python reader_plus_newlines.py <filename> <n>
"""
import socket
import sys

CARRIAGE_RETURN = chr(13)
NEWLINE_CHAR = chr(10)

def main(read_func, max_newlines = -1):
    output_buffer = ""
    newline_count = 0

    while True:
        d_bytes = read_func(8)
        if not d_bytes:
            # If this is a tcp connection, the other side closed the connection
            break
        d = d_bytes.decode("utf-8")
        newline_position = d.find(CARRIAGE_RETURN + NEWLINE_CHAR)
        while newline_position >= 0:
            newline_count += 1
            pre_newline, post_newline = d.split(CARRIAGE_RETURN + NEWLINE_CHAR, 1)
            # ---- Handle this line ----
            output_buffer += pre_newline
            print(f"[{newline_count}]{output_buffer}", end='', flush=True)
            if max_newlines > 0 and newline_count == max_newlines:
                exit(0)
            # ---- Get ready for the next line ---
            d = post_newline
            output_buffer = "" # Reset the output buffer
            newline_position = d.find(CARRIAGE_RETURN + NEWLINE_CHAR) # Keep looking in this chunk
        
        # Is there any data left in the buffer?
        if len(d) > 0:
            output_buffer += d
    # Print any remaining data in the buffer
    if len(output_buffer) > 0:
        print(f"[{newline_count + 1}]{output_buffer}", end='', flush=True)

if __name__ == "__main__":
    host = sys.argv[1]
    port = int(sys.argv[2   ])
    # AF_INET = IPv4, SOCK_STREAM = TCP
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, port))
        s.listen()
        while True:
            conn, addr = s.accept()
            with conn:
                print(f"\nNew connection from {addr}")
                main(conn.recv)
