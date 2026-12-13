tshark command:

	tshark -r capture-5.pcap -Y "eapol" `
	-T fields `
	-e frame.number `
	-e wlan.ta `
	-e wlan.da `
	-e wlan_rsna_eapol.keydes.msgnr `
	-e eapol.keydes.replay_counter `
	-e wlan.fc.retry

or use the wireshark filter

	eapol
end search for the destination address of the message 3

Packet 196, 364, 34 are the message 3

We retrieve the MAC address of the CLIENT

Find the reused CCMP packet numbers
wireshark command:

	wlan.fc.protected == 1 && wlan.ta == CLIENT_MAC (00:1a:1e:6d:ef:9b (HewlettPacka_6d:ef:9b))

To identify the employee traffic
Wireshark filter:

	wlan.fc.protected == 1 && wlan.ta == 8c:85:90:6d:80:57
-> wlan.ta = CLIENT_MAC

We have to chose the two frames with same CCMP Initialization Vector and same source address with major difference of length.
In this case the frame 206 and frame 455.

The python configuration will be:

	frame_number_1 = 206
	frame_number_2 = 455

Running the python script XOR.py we are able to retrieve the flag.

Result:

	user=m.rossi&password=netsec{07fe98579a43d845136a7995a309ce35}
