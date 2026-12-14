# Crack the office Wi-Fi
### Follow these steps to arrive at the solution.

First we convert [*capture-5.pcap*](capture-5.pcap) in a `.hc22000` file called [*capture.hc22000*](capture.hc22000) (you can find the converted file in the folder).

We put [*capture.hc22000*](capture.hc22000) in the Hashcat's folder.

To start the hashcat crack we open the terminal in the Hashcat's folder and we run this prompt:
	
	.\hashcat.exe -m 22000 -a 3 .\capture.hc22000 'Acme?d?d?d?d?d?d'

Command to show the result
	
	.\hashcat.exe -m 22000 .\capture.hc22000 --show

Hashcat result:

	Optimizers applied:
	* Zero-Byte
	* Brute-Force
	* Slow-Hash-SIMD-LOOP
	
	WPA*02*d5d15e0285d953fb5decea78893481c6*001a1e066a7c*3c22fb6a63e8*41636d652d57694669*10bee2b806f6101330b37948c7f7a23c4db76bd70b14a8ee0830d943bc28b366*0203007502010a000000000000000000017d9430216b3cc0a42d87115aa6039bb986cf06cc5388931f09b0c10b612e39ea000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001630140100000fac040100000fac040100000fac020000*80:Acme170277
	WPA*02*383dfc967be3820a2379a20a4063b535*001a1e066a7c*a483e705fe76*41636d652d57694669*adf1d9cf5c2f3b3b8e08f348d228500fd14349617debdad3d1d2be00079eac31*0203007502010a00000000000000000001172299c2b5cad2a20e76506beb96f8f32978efd98449f0ef32e2a6948cbaf65b000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001630140100000fac040100000fac040100000fac020000*82:Acme457020
	WPA*02*03577557559d3a1005fdb9267784695d*001a1e066a7c*dca632e6ec19*41636d652d57694669*13e2ff7e5409609f02dc38adf50f3a918579bd8ecb46f94e272dab3d65830564*0203007502010a000000000000000000013c66255c7de7f308e71eea9cfaf549fc5391663cff763ff6ae76e0a4e74fc4f9000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001630140100000fac040100000fac040100000fac020000*82:Acme457020
	
	Session..........: hashcat
	Status...........: Exhausted
	Hash.Mode........: 22000 (WPA-PBKDF2-PMKID+EAPOL)
	Hash.Target......: .\capture.hc22000
	Time.Started.....: Fri Nov 20 10:38:30 2026 (36 secs)
	Time.Estimated...: Fri Nov 20 10:39:06 2026 (0 secs)
	Kernel.Feature...: Pure Kernel (password length 8-63 bytes)
	Guess.Mask.......: Acme?d?d?d?d?d?d [10]
	Guess.Queue......: 1/1 (100.00%)
	Speed.#01........:    32529 H/s (107.56ms) @ Accel:32 Loops:819 Thr:70 Vec:1
	Recovered........: 3/4 (75.00%) Digests (total), 3/4 (75.00%) Digests (new), 1/2 (50.00%) Salts
	Progress.........: 2000000/2000000 (100.00%)
	Rejected.........: 0/2000000 (0.00%)
	Restore.Point....: 1000000/1000000 (100.00%), Salt:2/2, Iterations:4095
	Restore.Sub......: #01:0/0
	Candidate.Engine.: Device Generator
	Candidates.#01...: Acme196273 -> Acme739738

The fifth field contains the SSID in hexadecimal:

	41636d652d57694669

Decoding it we obtain:

	Acme-WiFi

We find 2 possible passwords associated to the SSID Acme-WiFi:
	
	Acme457020
	Acme170277
Trying the two keys we'll find that the correct one is:

	Acme457020
We decrypt the packets. To do that in wireshark we go in:
	
	Edit → Preferences → Protocols → IEEE 802.11

We filter the HTTP REQUESTS using the Wireshark filter:
	
	http.request
The one with the command POST gives us the flag.

	netsec{07b881c90055562ab574a0441c36922a}
