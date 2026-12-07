# Part 1: Client Program (Connection and Commands)

## 1. Responsibility

This part covers the client program (`client.py`). It is responsible for:

- Establishing a TCP connection with the server.
- Keeping the connection open so the user can run many commands without reconnecting.
- Implementing the `HELP`, `LIST` and `QUIT` commands.
- Receiving and displaying the list of files stored on the server.
- Handling invalid commands and connection errors without crashing.
- Passing `UPLOAD` and `DOWNLOAD` commands to the functions written in Part 2.

## 2. Connecting to the Server

The client creates a TCP socket (`AF_INET` for IPv4, `SOCK_STREAM` for TCP) and connects to the server's IP address on port **5001**. The server address is entered by the user when the program starts, so the client can run on a different machine from the server.

A 5-second timeout is used during connection, so the client reports an error instead of waiting forever if the server is off or the address is wrong. After the connection succeeds, the timeout is removed so the user can take as long as needed to type commands.

```python
def connect_to_server(host, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    sock.connect((host, port))
    sock.settimeout(None)
    return sock
```

## 3. Main Command Loop

After connecting, the client runs a loop that reads a command, executes it, and returns for the next one. The loop ends only when the user types `QUIT`. This is how multiple `LIST`, `UPLOAD` and `DOWNLOAD` operations are performed over the same TCP connection.

Commands are not case-sensitive (`list`, `List` and `LIST` are equivalent). Each input is split into a command and an optional argument, for example `UPLOAD report.pdf` becomes `UPLOAD` and `report.pdf`. Empty input is ignored, and an unknown command shows a message telling the user to type `HELP`.

## 4. Implemented Commands

| Command | What the client does |
|---|---|
| `HELP` | Prints the list of available commands. It is handled locally and sends nothing to the server. |
| `LIST` | Sends `LIST` to the server. The server replies with the number of files, followed by one file name per line. The client reads the count first, then reads that many names and prints them numbered. If the count is 0 it prints "No files on the server yet." |
| `QUIT` | Sends `QUIT` to the server, prints a goodbye message, then closes the socket and ends the program. |
| `UPLOAD <path>` | Checks that an argument was given, then calls the upload function from Part 2. |
| `DOWNLOAD <filename>` | Checks that an argument was given, then calls the download function from Part 2. |

Messages follow the server's format: each message is one line ending with a newline character (`\n`). The client reads server replies using a line-based reader created with `sock.makefile("rb")`.

```python
def list_files(sock, reader):
    sock.sendall(b"LIST\n")
    count = int(reader.readline().decode().strip())
    if count == 0:
        print("No files on the server yet.")
        return
    print("Files on server:")
    for number in range(1, count + 1):
        name = reader.readline().decode().strip()
        print(f"  {number}. {name}")
```

The complete code with comments is in `client.py`.

## 5. Error Handling

- **Server unreachable or wrong IP:** a clear error message is shown and the program exits normally.
- **Connection lost during use:** the client reports "Connection to the server was lost."
- **Unexpected server reply:** the client reports it instead of crashing.
- **Ctrl+C:** the client closes cleanly.
- **Cleanup:** the socket is always closed, even after an error, using a `finally` block.

## 6. Screenshots

> Insert the screenshots here (files are in the `screenshots` folder or uploaded with this report).

- Figure 1: Successful connection to the server and the command list.
- Figure 2: `HELP` command.
- Figure 3: `LIST` with an empty server folder.
- Figure 4: `LIST` showing uploaded files.
- Figure 5: Invalid command message.
- Figure 6: Several commands in one connection, without reconnecting.
- Figure 7: `QUIT` command.
- Figure 8: Server window showing the client connecting and disconnecting.
- Figure 9: Connection failure message when the server is off.

## 7. Problems Encountered and Solutions

| Problem | Solution |
|---|---|
| The terminal said `python` was not found, even though Python was installed. | We used the `py` launcher instead, which works without Python being added to the system PATH. |
| `LIST` showed "No files on the server yet" even though test files existed. | The test files were outside the server's `shared_files` folder. The server only reads that folder, so the files were moved into it. |
| The client code was not visible to teammates on GitHub. | The code was pushed to a separate branch (`client-part1`), while teammates were viewing `main`. Teammates switched to the branch to see it. |

## 8. Integration Note

`UPLOAD` and `DOWNLOAD` are implemented in Part 2. The client loop calls those functions when the user enters the corresponding commands.
