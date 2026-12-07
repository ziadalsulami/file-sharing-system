import socket
import time

from Transfer.upload import upload_file
from Transfer.download import download_file

SERVER_PORT = 5001  # the same port the server listens on

HELP_TEXT = """Commands:
  LIST                  Show server files
  UPLOAD <local path>   Upload a file
  DOWNLOAD <filename>   Download a file
  HELP                  Show commands
  QUIT                  Disconnect"""


def connect_to_server(host, port):
    """Create a TCP socket and connect it to the server."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)          # give up if no answer after 5 seconds
    sock.connect((host, port))  # the actual connection happens here
    sock.settimeout(None)       # no time limit for later commands
    return sock


def list_files(sock, reader):
    """Ask the server for its file names and print them."""
    sock.sendall(b"LIST\n")

    # first line from the server = how many files there are
    line = reader.readline()
    if not line:
        raise ConnectionError("Server closed the connection")
    count = int(line.decode().strip())

    if count == 0:
        print("No files on the server yet.")
        return

    print("Files on server:")
    for number in range(1, count + 1):
        name = reader.readline().decode().strip()
        print(f"  {number}. {name}")


def main():
    host = input("Enter server IP address: ").strip()

    try:
        sock = connect_to_server(host, SERVER_PORT)
    except OSError as error:
        print(f"Could not connect to the server: {error}")
        return

    # reader lets us read the server's replies line by line
    reader = sock.makefile("rb")
    print(f"Connected to {host}:{SERVER_PORT}\n")
    print(HELP_TEXT)

    try:
        while True:  # main loop: runs until the user types QUIT
            user_input = input("\n> ").strip()
            # start of the timer: the moment the user entered the command
            command_time = time.perf_counter()

            if not user_input:  # user just pressed Enter
                continue

            # split "UPLOAD report.pdf" into command and argument
            parts = user_input.split(maxsplit=1)
            command = parts[0].upper()
            argument = parts[1] if len(parts) > 1 else ""

            if command == "HELP":
                print(HELP_TEXT)

            elif command == "LIST":
                list_files(sock, reader)

            elif command == "UPLOAD":
                if not argument:
                    print("Usage: UPLOAD <local path>")
                else:
                    # strip('"') removes quotes added when a path is pasted
                    upload_file(sock, reader, argument.strip('"'), command_time)

            elif command == "DOWNLOAD":
                if not argument:
                    print("Usage: DOWNLOAD <filename>")
                else:
                    download_file(sock, reader, argument, command_time)

            elif command == "QUIT":
                sock.sendall(b"QUIT\n")  # say goodbye to the server
                print("Disconnected. Goodbye!")
                break

            else:
                print("Unknown command. Type HELP to see the commands.")

    except (ConnectionError, OSError) as error:
        print(f"Connection problem: {error}")
    except ValueError:
        print("The server sent an unexpected reply.")
    except (KeyboardInterrupt, EOFError):
        print("\nClosing the client.")
    finally:
        reader.close()
        sock.close()


if __name__ == "__main__":
    main()