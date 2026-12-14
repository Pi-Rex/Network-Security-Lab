# Key reinstallation
### Follow these steps to arrive at the solution.

We run this tshark command:

	tshark -r capture-5.pcap -Y "eapol" `
	-T fields `
	-e frame.number `
	-e wlan.ta `
	-e wlan.da `
	-e wlan_rsna_eapol.keydes.msgnr `
	-e eapol.keydes.replay_counter `
	-e wlan.fc.retry

We obtain:

	32      00:1a:1e:6d:ef:9b       8c:85:90:6d:80:57       1       1       False
	33      8c:85:90:6d:80:57       00:1a:1e:6d:ef:9b       2       1       False
	34      00:1a:1e:6d:ef:9b       8c:85:90:6d:80:57       3       2       False
	35      8c:85:90:6d:80:57       00:1a:1e:6d:ef:9b       4       2       False
	194     00:1a:1e:6d:ef:9b       3c:22:fb:22:e8:cb       1       1       False
	195     3c:22:fb:22:e8:cb       00:1a:1e:6d:ef:9b       2       1       False
	196     00:1a:1e:6d:ef:9b       3c:22:fb:22:e8:cb       3       2       False
	197     3c:22:fb:22:e8:cb       00:1a:1e:6d:ef:9b       4       2       False
	364     00:1a:1e:6d:ef:9b       8c:85:90:6d:80:57       3       3       False
	365     8c:85:90:6d:80:57       00:1a:1e:6d:ef:9b       4       3       False

Or we can do the same using this wireshark filter

	eapol
and search for the destination address of the message 3

Packet 34, 196, 364 are the message 3

The MAC address of the CLIENT associated to the retransmitted message is:

	8c:85:90:6d:80:57

We identify the frames with reused CCMP packet numbers belonging to the employee's client using the following Wireshark filter:

	wlan.fc.protected == 1 && wlan.ta == 8c:85:90:6d:80:57

We compare the CCMP packet numbers of the resulting frames and then select frames 206 and 455, which share the same PN and have a suitable payload overlap for the known-plaintext attack.

We configure the Python script with the following frame numbers:

```python
frame_number_1 = 206
frame_number_2 = 455
```

By running the Python script [XOR.py](XOR.py), we recovered the employee's login credentials.

Result:

	user=m.rossi&password=netsec{07fe98579a43d845136a7995a309ce35}
