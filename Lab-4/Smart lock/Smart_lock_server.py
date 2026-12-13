
#======================
#====== Imports =======
#======================

import socket
import re
import zlib

#===========================
#====== Configuration ====== 
#===========================

#For the server
HOST = "0.0.0.0"
PORT = 9101

COMMAND_HANDLE = 0x0037
STATUS_HANDLE = 0x0034 # or use 0x0039
OP_UNLOCK = 0x01

#For the KEY calculation
CIPHERTEXT = "4dd4cad775f129545a9967"
CHALLENGE = "528c0a48"
COUNTER = 0x001f

# Start above the highest counter observed in the capture
next_counter = 0x26

#Key calculation 
ciphertext = bytes.fromhex(CIPHERTEXT)
challenge = bytes.fromhex(CHALLENGE)
counter = (COUNTER).to_bytes(2, "little")
opcode = bytes([OP_UNLOCK])
data = opcode + counter + challenge

crc = zlib.crc32(data) & 0xffffffff
crc_bytes = crc.to_bytes(4, "little")

plaintext = data + crc_bytes

#plaintext = bytes.fromhex("...")

# retrieve the key
key = bytes(
    c ^ p for c, p in zip(ciphertext, plaintext)
)
print ("key:", key.hex())

KEY = bytes.fromhex(key.hex())
 

#=======================
#====== Functions ====== 
#=======================

# Building the encrypted frame
# constructs the command that will be sent to the smart lock
def build_frame(opcode, counter, challenge):

    # Construct the plaintext
    plain = (
        bytes([opcode])
        + counter.to_bytes(2, "little")
        + challenge
    )

    # Calculate the CRC-32
    crc = zlib.crc32(plain) & 0xFFFFFFFF
    plain += crc.to_bytes(4, "little")

    # Encrypt the frame
    return bytes(p ^ k for p, k in zip(plain, KEY))

# Decrypting and validating the response
# performs the reverse operation of build_frame()
def decrypt_frame(cipher):
    plain = bytes(c ^ k for c, k in zip(cipher, KEY))

    opcode = plain[0]
    counter = int.from_bytes(plain[1:3], "little")
    challenge = plain[3:7]
    crc = int.from_bytes(plain[7:11], "little")

    crc_ok = (zlib.crc32(plain[:7]) & 0xFFFFFFFF) == crc

    return opcode, counter, challenge, crc_ok

# Handling a client connection
# manages the communication with one connected client
def handle_connection(conn, address):
    global next_counter

    print(f"\n[+] Connection from {address}")

    reader = conn.makefile("rwb", buffering=0)

    try:
        # 1. Receive challenge notification
        line = reader.readline().decode().strip()
        print(f"[<] {line}")

        match = re.fullmatch(
            r"NOTIFY 0x([0-9a-fA-F]+) ([0-9a-fA-F]{8})",
            line
        )

        if not match:
            print("[!] Invalid challenge notification")
            return

        challenge_handle = int(match.group(1), 16)
        challenge = bytes.fromhex(match.group(2))

        print(f"[+] Challenge handle: 0x{challenge_handle:04x}")
        print(f"[+] Challenge: {challenge.hex()}")

        # 2. Construct unlock command
        counter = next_counter
        next_counter += 1

        frame = build_frame(OP_UNLOCK, counter, challenge)

        command = f"WRITE 0x{COMMAND_HANDLE:04x} {frame.hex()}\n"

        print(f"[>] {command.strip()}")
        print(f"[+] Counter: {counter}")

        # 3. Send command
        reader.write(command.encode())

        # 4. Receive status notification
        response = reader.readline().decode().strip()
        print(f"[<] {response}")

        match = re.fullmatch(
            r"NOTIFY 0x([0-9a-fA-F]+) ([0-9a-fA-F]{22})",
            response
        )

        if not match:
            print("[!] Invalid status notification")
            return

        status_handle = int(match.group(1), 16)
        status_frame = bytes.fromhex(match.group(2))

        # Verify the response
        opcode, resp_counter, resp_challenge, crc_ok = (
            decrypt_frame(status_frame)
        )

        print(f"[+] Status handle: 0x{status_handle:04x}")
        print(f"[+] Response opcode: 0x{opcode:02x}")
        print(f"[+] Response counter: {resp_counter}")
        print(f"[+] CRC valid: {crc_ok}")

        if status_handle == STATUS_HANDLE and opcode == 0x00 and crc_ok:
            print("[+] UNLOCK SUCCESS")
        else:
            print("[-] UNLOCK FAILED")

    except Exception as e:
        print(f"[!] Error: {e}")

    finally:
        reader.close()

# Starting the TCP server
def main():
    print(f"Starting smart lock server on {HOST}:{PORT}")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        server.bind((HOST, PORT))
        server.listen(5)

        print("[+] Server listening...")

        # The checker is expected to initiate two connections.
        for i in range(2):
            print(f"\nWaiting for connection {i + 1}/2...")

            conn, address = server.accept()

            with conn:
                handle_connection(conn, address)

        print("\n[+] Finished handling both connections.")

# Starts the program
if __name__ == "__main__":
    main()
