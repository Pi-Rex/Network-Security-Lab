import socket
import threading

# Address and port 
HOST = "0.0.0.0"
PORT = 9001

# Shared storage 
storage = {}
# creates a lock, which is used to control access 
#   to shared resources when multiple threads are running.
storage_lock = threading.Lock()

def handle_command(message):
    message = message.strip() # removes whitespace characters from the beginning and the end of a string.

    # Message PING
    if message == "PING":
        return "PONG"

    # Message PONG
    elif message.startswith("ECHO "):
        return message[5:] # Return the message without PONG

    # Message SET
    elif message.startswith("SET "):
        parts = message.split(" ", 2) # divides a string into multiple parts (max 3) using " " as a separator.

        # if a part is missing (key or text) returns an error
        if len(parts) < 3 or not parts[1] or not parts[2]: 
            return "ERR"

        key = parts[1] # part 1 is the key
        value = parts[2] # part 2 is the text

        storage[key] = value # save the text in a dictionary and use as key the variable key

        return "OK" # return OK if everything goes all right

    # Message GET
    elif message.startswith("GET"):
        parts = message.split() # split the message in two parts 

        # return an error if the key is not present or there is an error dividing the message
        if len(parts) != 2 or parts[0] != "GET":
            return "ERR" 

        key = parts[1] # assign the key to the variable

        # if key is present in the dictionary return the text stored
        if key in storage:
            return storage[key]
        # if the key is not found
        else: 
            return "NOT_FOUND"

    # Incorrect message
    else:
        return "ERR"


def handle_client(conn, addr):
    print(f"Connection from {addr}")

    with conn:
        buffer = "" # buffer implement for segmented packets

        while True:
            data = conn.recv(1024) # receive the data

            if not data: # if not receives data
                break

            buffer += data.decode("utf-8") # create the complete message

            # Extract all complete messages
            while "\n" in buffer:
                message, buffer = buffer.split("\n", 1) # split multiple commands

                response = handle_command(message) # process the command 

                conn.sendall((response + "\n").encode("utf-8")) # send the response

    print(f"Disconnected: {addr}")



def start_server():
    # create a TCP socket using IPv4
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        # Configures an option of the TCP socket
        server.setsockopt(
            socket.SOL_SOCKET, # Specifies that we are configuring a socket-level option
            socket.SO_REUSEADDR, # Enables address reuse 
            1 # Enables the option (1 = True)
            )

        # Bind and listen
        server.bind((HOST, PORT)) # associate the socket with port 9001
        server.listen() # allows incoming connection

        # Wait at most 1 second for a new connection
        server.settimeout(1.0)

        print(f"TCP server listening on port {PORT}")

        try:
            while True:
                try:
                    conn, addr = server.accept() # waits for a client and establishes the connection

                    # Create a new thread for each client
                    client_thread = threading.Thread(
                        target=handle_client, # function that handle the client
                        args=(conn, addr), # Specifies the arguments that will be passed to the function
                        daemon=True # Specifies that the thread is a daemon thread
                    )
                    # Start the thread
                    client_thread.start()
                
                except socket.timeout:
                    # No connection arrived: check again
                    continue

        
        # Stop the server with ctlr+c
        except KeyboardInterrupt:
            print("\nStopping server...")

        finally:
            server.close()
            print("Server socket closed.")

# start the server
if __name__ == "__main__":
    start_server()
