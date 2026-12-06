import socket
import os
import threading

HOST = '0.0.0.0' #listen to all interfaces
PORT = 5001

os.makedirs('shared_files', exist_ok=True)