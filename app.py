import socket
import os

SERVER_IP = "127.0.0.1"   # same computer; use the server's real IP (e.g. 192.168.1.100) from another computer
PORT = 5001

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((SERVER_IP, PORT))
reader = client.makefile("rb")


def reply():
    return reader.readline().decode().strip()


# 1. make a small test file to upload
with open("hello.txt", "wb") as f:
    f.write(b"Hello from the test client!")
size = os.path.getsize("hello.txt")

# 2. UPLOAD
client.sendall(f"UPLOAD|hello.txt|{size}\n".encode())
answer = reply()
print("UPLOAD ->", answer)
if answer == "READY":
    with open("hello.txt", "rb") as f:
        client.sendall(f.read())
    print("UPLOAD ->", reply())

# 3. UPLOAD the same name again (should say it already exists)
client.sendall(f"UPLOAD|hello.txt|{size}\n".encode())
print("DUPLICATE ->", reply())

# 4. LIST
client.sendall(b"LIST\n")
count = int(reply())
print("LIST ->", count, "file(s)")
for i in range(count):
    print("   ", reply())

# 5. DOWNLOAD a file that does not exist
client.sendall(b"DOWNLOAD|nothing.txt\n")
print("MISSING ->", reply())

# 6. DOWNLOAD the uploaded file
client.sendall(b"DOWNLOAD|hello.txt\n")
answer = reply()
print("DOWNLOAD ->", answer)
if answer.startswith("OK"):
    size = int(answer.split("|")[1])
    data = reader.read(size)
    print("    content:", data.decode())

# 7. QUIT
client.sendall(b"QUIT\n")
reader.close()
client.close()
print("Done")
