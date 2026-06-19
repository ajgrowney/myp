# 01: They won't byte

Files aren't text. They are bytes.

What we'll use:

    - https://en.wikipedia.org/wiki/UTF-8: to learn about utf-8
    - `ls -lh`: see the file size
    - `hexdump -C`: to see the bytes
    - `file -I <file>`: to see the file encoding

- Bonus: Also show the `lsof` on the process to show the file being open

# 02: Intro to Protocols

Reading the first n lines of a file. Decide on how much to read and how to process what you read.

You'll learn about:

- buffering 

# 03: Sockets

Files are a simple way that we persist an ordered set of bytes that we'll want to use later

If we want to transfer those bytes to another machine, we have to transfer them. 

Change `read` to `recv` and you have real-time processing of bytes from a socket.

Connect with `nc` and show the connection in `lsof`:

    - lsof -p <PID>
    - lsof -i <:server_port>
    - lsof -i <:client_port>

Try with curl, show the weird behavior with the carriage returns, move over to the `crlf_reader.py` and it wor...
Wait, it's just hanging. What's going on?

# 04: It's a conversation

When do we determine when to talk and when to listen?

THAT is the protocol.

- https://www.rfc-editor.org/rfc/rfc9110.html

