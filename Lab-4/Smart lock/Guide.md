
Wireshark command: 
```text
btatt
```
-> inspect Bluetooth Attribute Protocol packets

We find for "Sent Write Request" a Handle = 0x0035 or a Handle =0x0037 (COMMAND_HANDLE in the python script), both of them work.
We find for "Rcvd Handle Value Notification" a Handle = 0x0034 or Handle = 0x0039 (STATUS_HANDLE in the python script). We can use it one of the two.

Wireshark command:

	btatt.opcode == 0x12 
	-> filters BLE Write Request

We take the value = 4dd4cad775f129545a9967

Wireshak command:
	btatt.opcode == 0x1b 
	-> filters Handle Value Notification
We find the value = 528c0a48 (associated with the Write Request (sent after))

Wireshak command:
	btatt.opcode == 0x0b
	-> filters Rcvd Read Response
We find value = 1e00 (associated to the Write Request). The first two cipher represent the couter_value-1. The couter value associated to the cyohertext in python will be 1f


Wireshak command:
	btatt.opcode == 0x0b
	-> filters Rcvd Read Response
We find for the last message the value = 2400. The first two cipher represent the couter_value-1
