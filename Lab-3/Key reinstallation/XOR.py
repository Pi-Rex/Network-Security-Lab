from scapy.all import rdpcap, Dot11CCMP

# Path to the PCAP file
pcap_file = "Punto2//capture-5.pcap"

# Number of the frame to extract (Wireshark numbering starts at 1)
frame_number_1 = 206
frame_number_2 = 455

# Read the capture
packets = rdpcap(pcap_file)

# Check if the frame exists
if 1 <= frame_number_1 <= len(packets) and 1 <= frame_number_2 <= len(packets):

    # Extract the selected frame
    packet_1 = packets[frame_number_1 - 1]
    packet_2 = packets[frame_number_2 - 1]

    # Extract frame data as a hexadecimal string
    data_1 = bytes(packet_1).hex()
    data_2 = bytes(packet_2).hex()

    # Print packet details
    #Packet_1
    #print(f"Frame number: {frame_number_1}")
    #print(packet.show(dump=True))
    # Print raw packet data in hexadecimal
    #print("\nRaw data (hex):")
    #print(bytes(packet_1).hex())

    #Packet_2
    #print(f"Frame number: {frame_number_2}")
    #print(packet.show(dump=True))
    # Print raw packet data in hexadecimal
    #print("\nRaw data (hex):")
    #print(bytes(packet_2).hex())

else:
    print(f"Frame {frame_number_1} or/and {frame_number_2} does not exist.")

# func that does the XOR
def xor_bytes(a, b):
    return bytes(x ^ y for x, y in zip(a, b))

# ciphertext
ciphertext1 = bytes(packet_1[Dot11CCMP].data) # gives the encrypted payloads without the MAC and CCMP
ciphertext2 = bytes(packet_2[Dot11CCMP].data) # 

# XOR the two encrypted payloads
xor_result = xor_bytes(ciphertext1, ciphertext2)

# Read the known plaintext
with open("Punto2//expense-form.txt", "rb") as f:
    known_plaintext = f.read()

# The expense form starts at offset 48
offset = 48

# Exclude the final 8 bytes (CCMP authentication tag)
length = min(
    len(known_plaintext),
    len(xor_result) - offset - 8
)

# Recover the second plaintext
recovered = xor_bytes(
    xor_result[offset:offset + length],
    known_plaintext[:length]
)

print(recovered.decode("ascii"))