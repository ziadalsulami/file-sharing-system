import socket
import os
import threading
from loader import Loader #nice loading animation

HOST = '0.0.0.0' #listen to all interfaces
PORT = 5001
#  central storage location
os.makedirs('shared_files', exist_ok=True) 

#this function handles client requests for each thread
def handle_client(client):
    #create a binary file reader with the socket
    reader = client.makefile("rb")
    #covert bit->byte and split with |
    try:
      while True:
          command = reader.readline().decode().strip()
          if not command:
              break
          
        # 0-> operation, 1-> file, 2-> size
          parts = command.split('|')
          action = parts[0]

          #LIST FILES
          if action == 'LIST':
              #list files in the shared_file
              files = os.listdir("shared_files")
              client.sendall(f"{len(files)}\n".encode())
              #print file per line
              for name in files:
                client.sendall(f"{name}\n".encode())

          #UPLOAD FILES
          elif action == 'UPLOAD':
             filename = os.path.basename(parts[1])
             size = int(parts[2])
             path = os.path.join("shared_files", filename)

             #check for duplicate files
             if os.path.exists(path):
                client.sendall(b"ERROR| FILE ALREADY EXISTS\n")
                continue 
             
             client.sendall(b"READY\n")

             #create the new file  
             with open(path, "wb") as file:
                remaining = size
                while remaining >0:
                   data = reader.read(min(4096, remaining))
                   #if nothing arrives end
                   if not data:
                      break
                   file.write(data)
                   remaining = remaining - len(data)

             if remaining >0:
               os.remove(path)
               print("ERROR| UPLOAD INTURRUPTED")
               break
             client.sendall(b"UPLOAD SUCCESSFUL\n")


             #DOWNLOAD FILES
          elif action == "DOWNLOAD":
             filename = os.path.basename(parts[1])
             path = os.path.join("shared_files", filename)
             #check if it really exists
             if os.path.isfile(path):
                size = os.path.getsize(path)
                #tell the client that file was found and is of size X
                client.sendall(f'OK | {size}\n'.encode())

                with open(path, "rb") as file:
                   while True:
                      data = file.read(4096)
                      if not data:
                         break
                      client.sendall(data)

             else:
                client.sendall(b"ERROR| FILE NOT FOUND\n")

                #DISCONNET
          elif action == "QUIT":
             break
          else:
             client.sendall(b"ERROR| UNKOWN COMMAND\n")
    except (IndexError, ValueError):
       client.sendall(b"ERROR| INVALID REQUEST\n")
    except ConnectionError:
       print("CONNECTION LOST")

    reader.close()
    client.close()
    print("CLIENT DISCONNECTED")


# start server
server = socket.socket(
    socket.AF_INET, #ipv4
    socket.SOCK_STREAM #tcp
)
server.bind((HOST,PORT))
server.listen()
print("Server is running on port ", PORT)

try:
   while True:
     loader = Loader('Waiting for clients...', 'Client connected!').start()
     client, address = server.accept() #returns socket (client) and tuple (ip and port)
     loader.stop()
     print("Connected: ", address)

     #multithreading to allow multiple hosts
     thread = threading.Thread(
        target = handle_client, #thread will run this function
        args=(client,), #it will pass tuple of a client  
        daemon=True #background thread
      )
     
     thread.start()

except KeyboardInterrupt:
  loader.done=True
  print("\n Server stopped")
finally:
  server.close()

