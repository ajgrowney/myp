"""
Bytes are just bytes. The `\n` is just a character, 
but when we view the bytes in a text editor, it's
interpreted as a new-line.

Goal: print the first `n` "lines" of a file

Problem: read() doesn't actually look at what bytes are in the chunk.

Usage: python reader_plus_newlines.py <filename> <n>
"""
import sys

NEWLINE_CHAR = b"\n"

def main(file_obj, max_newlines = -1):
    output_buffer: bytes = b""
    newline_count = 0

    while True:
        chunk = file_obj.read(8)
        if not chunk:
            break
        newline_position = chunk.find(NEWLINE_CHAR)
        while newline_position >= 0:
            newline_count += 1
            pre_newline, post_newline = chunk.split(NEWLINE_CHAR, 1)
            # ---- Handle this line ----
            output_buffer += pre_newline
            print(f"[{newline_count}]{output_buffer.decode("utf-8")}", end='')
            if max_newlines > 0 and newline_count == max_newlines:
                return
            # ---- Get ready for the next line ---
            chunk = post_newline
            output_buffer = b"" # Reset the output buffer
            newline_position = chunk.find(NEWLINE_CHAR) # Keep looking in this chunk
        
        # Is there any data left in the buffer?
        if chunk:
            output_buffer += chunk
    # Print any remaining data in the buffer
    if output_buffer:
        print(f"[{newline_count + 1}]{output_buffer}", end='')

if __name__ == "__main__":
    if len(sys.argv) < 2:
        main(sys.stdin.buffer)
    else:
        filename = sys.argv[1]
        max_newlines = int(sys.argv[2])

        with open(filename, "rb") as f:
            main(f, max_newlines)
