# GATT log
### Follow these steps to arrive at the solution.

We use this Wireshark filter to find the target sensor:

	btcommon.eir_ad.entry.device_name == "ENV-MeetingRoom"

The Source address is: 

	LynxInnovati_9:29:fd (c4:7c:8d:19:29:fd)

We use this Wireshark filter to display the BLE advertising packets sent:

	btle.advertising_address == c4:7c:8d:19:29:fd

Inspecting the Bluetooth Low Energy Link Layer -> Link Layer Data -> Access Address the CONNECT_IND packet
we find as Access Address 
	
	0x94C92229 
to be replaced in the python script.

	# In the python file:
	TARGET_ACCESS_ADDRESS = 0x94C92229

We use this Wireshark filter to displays only the Read By Type Response packets belonging to the BLE connection identified by access address:

	btle.access_address == 0x94c92229 && btatt.opcode == 0x09

We expand the packet 26 and we find as Characteristic Value Handle 0x003b associated to the Service UUID 6e400001-b5a3-f393-e0a9-e50e24dc4179.
Replace the Characteristic Value Handle 0x003b in LOG_HANDLE in the python script.

	#In the python file:
	LOG_HANDLE = 0x003B

Final python configuration:

	TARGET_ACCESS_ADDRESS = 0x94C92229
	LOG_HANDLE = 0x003B

Now we run the python script [Extract_Fragments.py](Lab-4/GATT%20log/Extract_Fragments.py).

Analyzing the result of the python script:

	RECONSTRUCTED LOG
	============================================================
	2026-11-24T00:00Z MeetingRoom T=21.9C H=48% CO2=448ppm
	2026-11-24T01:00Z MeetingRoom T=22.5C H=48% CO2=412ppm
	2026-11-24T02:00Z MeetingRoom T=22.1C H=50% CO2=401ppm
	2026-11-24T03:00Z MeetingRoom T=21.6C H=49% CO2=471ppm
	2026-11-24T04:00Z MeetingRoom T=21.8C H=51% CO2=481ppm
	2026-11-24T05:00Z MeetingRoom T=21.6C H=51% CO2=535ppm
	2026-11-24T06:00Z MeetingRoom T=21.2C H=51% CO2=630ppm
	2026-11-24T07:00Z MeetingRoom T=21.3C H=48% CO2=713ppm
	2026-11-24T08:00Z MeetingRoom T=21.6C H=51% CO2=635ppm
	2026-11-24T09:00Z MeetingRoom T=21.7C H=52% CO2=692ppm
	2026-11-24T12:13Z MeetingRoom NOTE projector cable missing (Esposito), code netsec{d099ad383654593d3334e593a0664915}
	2026-11-24T10:00Z MeetingRoom T=21.1C H=54% CO2=775ppm
	2026-11-24T11:00Z MeetingRoom T=20.7C H=56% CO2=847ppm
	2026-11-24T12:00Z MeetingRoom T=20.5C H=56% CO2=945ppm
	2026-11-24T13:00Z MeetingRoom T=20.7C H=53% CO2=1049ppm
	2026-11-24T14:00Z MeetingRoom T=20.8C H=50% CO2=1126ppm
	2026-11-24T15:00Z MeetingRoom T=20.3C H=49% CO2=1089ppm
	2026-11-24T16:00Z MeetingRoom T=20.4C H=50% CO2=1150ppm
	2026-11-24T17:00Z MeetingRoom T=20.5C H=53% CO2=1075ppm
	2026-11-24T18:00Z MeetingRoom T=20.9C H=53% CO2=1141ppm
	2026-11-24T19:00Z MeetingRoom T=20.5C H=52% CO2=1199ppm
	2026-11-24T20:00Z MeetingRoom T=21.0C H=49% CO2=1157ppm

We are able to retrieve the flag 

	netsec{d099ad383654593d3334e593a0664915}
