
import os
import time

CHUNK_SIZE = 64 * 1024


def upload_file(client_socket, reader, file_path, command_time):

    # Check if the file exists
    if not os.path.isfile(file_path):
        print("Error: File does not exist.")
        return False

    filename = os.path.basename(file_path)

    # Check if the filename contains invalid characters
    if not filename or any(c in filename for c in ("|", "\n", "\r")):
        print("Error: Invalid filename.")
        return False

    file_size = os.path.getsize(file_path)

    # Open the file before sending the request
    try:
        file = open(file_path, "rb")
    except OSError as error:
        print(f"Error: Cannot open file: {error}")
        return False

    try:
        with file:

            # Send the upload request to the server
            request = f"UPLOAD|{filename}|{file_size}\n"
            client_socket.sendall(request.encode())

            # Wait for the server's response
            response = reader.readline()

            if not response:
                raise ConnectionError("Server disconnected.")

            response = response.decode().strip()

            if response != "READY":
                print(f"Upload failed: {response}")
                return False

            remaining = file_size

            # Read and send the file in chunks
            while remaining > 0:
                data = file.read(min(CHUNK_SIZE, remaining))

                if not data:
                    raise ConnectionError("File changed during upload.")

                client_socket.sendall(data)
                remaining -= len(data)

            # Wait for the server to confirm the upload
            confirmation = reader.readline()

            if not confirmation:
                raise ConnectionError("Server disconnected.")

            confirmation = confirmation.decode().strip()

            # Check if the server reported an error
            if confirmation.startswith("ERROR"):
                print(f"Upload failed: {confirmation}")
                return False

            if confirmation != "UPLOAD SUCCESSFUL":
                raise ConnectionError(f"Unexpected response: {confirmation}")

            # Calculate the total upload time
            elapsed_time = time.perf_counter() - command_time

            print(f"Uploaded successfully: {filename}")
            print(f"Upload time: {elapsed_time:.4f} seconds")

            return True

    except (OSError, UnicodeError) as error:
        raise ConnectionError(f"Upload interrupted: {error}") from error

  