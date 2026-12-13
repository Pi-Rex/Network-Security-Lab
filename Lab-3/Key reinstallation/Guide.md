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

We have to chose the two frames with same CCMP Initialization Vector and same source address with major difference of length
In this case the frame 206 and frame 455

We put the data of the two frames in the python script and we retrieve the flag
