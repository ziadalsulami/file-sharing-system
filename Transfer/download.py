import os
import time

CHUNK_SIZE = 64 * 1024


def download_file(client_socket, reader, filename, command_time):

    # Check the filename to make sure it is valid
    if (
        not filename
        or filename != os.path.basename(filename)
        or any(c in filename for c in ("|", "\n", "\r", "\\"))
    ):
        print("Error: Invalid filename.")
        return False

    # Create the downloads folder if it doesn't exist
    try:
        os.makedirs("downloads", exist_ok=True)
    except OSError as error:
        print(f"Error: Cannot create downloads folder: {error}")
        return False

    try:
        # Send a request to download the file
        request = f"DOWNLOAD|{filename}\n"
        client_socket.sendall(request.encode())

        # Wait for the server's response
        response = reader.readline()

        if not response:
            raise ConnectionError("Server disconnected.")

        response = response.decode().strip()

        # Check if the file was found
        if response.startswith("ERROR"):
            print(f"Download failed: {response}")
            return False

        # Get the file size from the server's response
        parts = response.split("|")

        if len(parts) != 2 or parts[0].strip() != "OK":
            raise ConnectionError("Invalid server response.")

        file_size = int(parts[1].strip())

        if file_size < 0:
            raise ConnectionError("Invalid file size.")

    except (OSError, UnicodeError, ValueError) as error:
        raise ConnectionError(f"Download request failed: {error}") from error

    save_path = os.path.join("downloads", filename)
    temp_path = save_path + ".part"

    try:
        # Save the file temporarily while downloading
        with open(temp_path, "wb") as file:

            remaining = file_size

            while remaining > 0:
                data = reader.read(min(CHUNK_SIZE, remaining))

                if not data:
                    raise ConnectionError("Download interrupted.")

                file.write(data)
                remaining -= len(data)

        # Rename the file after the download finishes
        os.replace(temp_path, save_path)

        # Calculate the total download time
        elapsed_time = time.perf_counter() - command_time

        print(f"Downloaded successfully: {filename}")
        print(f"Saved to: {save_path}")
        print(f"Download time: {elapsed_time:.4f} seconds")

        return True

    except (OSError, ConnectionError) as error:

        # Remove the temporary file if the download fails
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except OSError:
            pass

        raise ConnectionError(f"Download interrupted: {error}") from error
