# Smart lock
### Follow these steps to arrive at the solution.
We inspect the Bluetooth Attribute Protocol packets using the Wireshark filter: 

	btatt

We find for "Sent Write Request" a Handle =0x0037 (COMMAND_HANDLE in the python script).
We find for "Rcvd Handle Value Notification" Handle = 0x0039 (STATUS_HANDLE in the python script). We can use it one of the two.
	
	# To insert in the python script
	COMMAND_HANDLE = 0x0037
	STATUS_HANDLE = 0x0039

We filter the Sent Write Request with the Wireshark filter:

	btatt.opcode == 0x12

We take the value = 4dd4cad775f129545a9967
	
	# In the python file
	CIPHERTEXT = "4dd4cad775f129545a9967"

We filter the Handle Value Notification Request with the Wireshark filter:

	btatt.opcode == 0x1b

We find the value = 528c0a48 (associated with the Write Request that is sent after)
	
	# In the python file 
	CHALLENGE = "528c0a48"

We filter the Rcvd Read Response using the Wireshark filter:

	btatt.opcode == 0x0b

We find the value = 1f00 (associated to the Sent Write Request sent before). The first two cipher represent the couter_value.

	# In python
	COUNTER = 0x001f

To filter the Rcvd Read Response we use the Wireshak filter:

	btatt.opcode == 0x0b
	
We find for the last message the value = 2400. But after that there is another request. In the code we will put 

	#In the python code
	next_counter = 0x26

The final configuration in the python script will be:

	## CONFIGURATION ##
	COMMAND_HANDLE = 0x0037
	STATUS_HANDLE = 0x0039
	OP_UNLOCK = 0x01
	
	#For the KEY calculation
	CIPHERTEXT = "4dd4cad775f129545a9967"
	CHALLENGE = "528c0a48"
	COUNTER = 0x001f
	
	# Start above the highest counter observed in the capture
	next_counter = 0x26

Now we can run the python script [*Smart_lock_server.py*](Lab-4/Smart%20lock/Smart_lock_server.py) and retreave the flag.


