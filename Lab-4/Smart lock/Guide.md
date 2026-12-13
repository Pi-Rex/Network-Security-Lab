
Wireshark command: 

	btatt
-> inspect Bluetooth Attribute Protocol packets

We find for "Sent Write Request" a Handle =0x0037 (COMMAND_HANDLE in the python script).
We find for "Rcvd Handle Value Notification" a Handle = 0x0034 or Handle = 0x0039 (STATUS_HANDLE in the python script). We can use it one of the two.
	
	# To insert in the python script
	COMMAND_HANDLE = 0x0037
	STATUS_HANDLE = 0x0034 # or use 0x0039

Wireshark command:

	btatt.opcode == 0x12 
-> filters BLE Sent Write Request

We take the value = 4dd4cad775f129545a9967
	
	# In the python file
	ciphertext = bytes.fromhex("4dd4cad775f129545a9967")

Wireshak command:

	btatt.opcode == 0x1b
-> filters Handle Value Notification
We find the value = 528c0a48 (associated with the Write Request that is sent after)
	
	# In the python file 
	challenge = bytes.fromhex("528c0a48")

Wireshak command:

	btatt.opcode == 0x0b
-> filters Rcvd Read Response
We find value = 1f00 (associated to the Sent Write Request sent before). The first two cipher represent the couter_value-1.

	# In python
	counter = (0x001f).to_bytes(2, "little")

Wireshak command:

	btatt.opcode == 0x0b
-> filters Rcvd Read Response
We find for the last message the value = 2400. But after that there is another request. In the code we will put 

	next_counter = 0x26

The final configuration in the python script will be:

	## CONFIGURATION ##
	COMMAND_HANDLE = 0x0037
	STATUS_HANDLE = 0x0034 # or use 0x0039
	OP_UNLOCK = 0x01
	
	#For the KEY calculation
	CIPHERTEXT = "4dd4cad775f129545a9967"
	CHALLENGE = "528c0a48"
	COUNTER = 0x001f
	
	# Start above the highest counter observed in the capture
	next_counter = 0x26

Now we can run the python script Smart_lock_server.py and retreave the flag.


