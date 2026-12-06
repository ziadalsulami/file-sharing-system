in cmd write
netstat -ano | findstr :5001
to see who is connected to the server

current output is
  TCP    0.0.0.0:5001           0.0.0.0:0              LISTENING       36788

meaning the server uses TCP, it is listening to all address (0.0.0.0) at port 5001
no one is connected to it yet, it is in a listening state, last number is PID