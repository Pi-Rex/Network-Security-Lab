# Network Security Lab

This repository contains the solutions and documentation for the exercises developed during the **Network Security** course.

Each exercise is organized into a dedicated folder containing the code developed to solve the task and, when applicable, a step-by-step guide describing the analysis performed using tools such as **Wireshark** and **TShark**.

The main goal of this repository is to document the problem-solving process, making it possible to understand, reproduce, and verify the solutions.

## Repository Structure

The repository is organized into folders, one for each lab exercise.

```text
Network-Security-Lab/
│
├── Lab-1/
│   ├── TCP: line-based server/
│   │   └── TCP_Server.py
│   │
│   ├── HTTP: mini API/
│   │   └── HTTP_Server.py
│   │ 
│   ├── HTTPS: TLS, session and mTLS/
│   │   ├── HTTPs_server.py
│   │   ├── ca.crt
│   │   ├── server.crt
│   │   └── server.key
│   │
│   ├── HTTP3: QUIC/
│   │   ├── QUIC_Server.py
│   │   ├── cert.pem
│   │   └── key.pem
│   │
│   └── Onion: hidden service/
│       ├── TOR.py
│       ├── torrc.txt
│       └── README.md
│
├── Lab-2/
│   ├── Who is behind the NAT?/
│   |   ├── Find_the_flag.py
│   |   ├── capture-5.pcap
│   |   └── README.md
|   |
│   └── Which app is calling home?/
│       ├── Guide.md
│       ├── capture-5.pcap
│       └── clienthello.txt
│
├── Lab-3/
│   ├── Crack the office Wi-Fi/
│   |   ├── Guide.md
│   |   ├── capture-5.pcap
│   |   └── capture.hc22000
|   |
│   └── Key reinstallation/
│       ├── Guide.md
│       ├── capture-5.pcap
│       └── XOR.py
│
├── Lab-4/
│   ├── GATT log/
│   |   ├── Guide.md
│   |   ├── capture-5.pcap
│   |   └── Extract_Fragments.py
|   |
│   └── Smart lock/
│       ├── Guide.md
│       ├── capture-5.pcap
│       └── Smart_lock_server.py
│
├── README.md
│
└── environment.yaml
```

## Exercises

Each exercise folder contains the resources needed to understand and reproduce its solution.

Depending on the nature of the task, you may find:

- **Source code:** Python scripts developed to automate the analysis or solve the exercise.
- **Guides:** Schematic guides illustrating the steps taken to obtain the solution in order to be replicable.
- **Additional files:** Files required to solve the exercises, such as packet captures and configuration files.

## Tools and Technologies

The exercises make use of different tools and technologies, including:

- **Python** – scripting, automation, and network traffic analysis. In the file *envinment.yaml* you can find the libraries needed to compile the scripts.
- **Wireshark** – graphical packet inspection and protocol analysis.
- **TShark** – command-line packet analysis and filtering.
- **TOR** – create and run an onion service (needed only for the [*Lab-1/Onion: hidden service*](Lab-1/Onion%3A%20hidden%20service/)).
- **Hashcat** – command-line password cracker (needed only for the [*Lab-3/Crack the office Wi-Fi*](Lab-3/Crack%20the%20office%20Wi-Fi/)).
- **Networking and security protocols** – TCP/IP, TLS, HTTPS, QUIC, WPA2, Bluetooth Low Energy (BLE), and others.

## How to Use This Repository

1. Navigate to the folder corresponding to the exercise you are interested in.
2. Check the source code and install any required dependencies.
3. Follow the documented commands and analysis steps to reproduce the results.

**Note:** Some exercises require the original network capture files (`.pcap`) or other input files. These should be placed in the appropriate exercise folder before running the scripts.

## Exercises

### Lab 1

- [Exercise 1 - "TCP: line-based server"](Lab-1/TCP%3A%20line-based%20server/)
- [Exercise 2 - "HTTP: mini API"](Lab1-1/HTTP%3A%20mini%20API/)
- [Exercise 3 - "HTTPS: TLS, session and mTLS"](Lab-1/HTTPS%3A%20TLS%2C%20session%20and%20mTLS/)
- [Exercise 4 - "HTTP/3: QUIC"](Lab1-1/HTTP3%3A%20QUIC/)
- [Exercise 5 - "Onion: hidden service"](Lab-1/Onion%3A%20hidden%20service/)

### Lab 2

- [Exercise 1 - "Who is behind the NAT?"](Lab-2/Who%20is%20behind%20the%20NAT%3F/)
- [Exercise 2 - "Which app is calling home?"](Lab-2/Which%20app%20is%20calling%20home%3F/)

### Lab 3

- [Exercise 1 - "Crack the office Wi-Fi"](Lab-3/Crack%20the%20office%20Wi-Fi/)
- [Exercise 2 - "Key reinstallation"](Lab-3/Key%20reinstallation/)

### Lab 4

- [Exercise 1 - "GATT log"](Lab-4/GATT%20log/)
- [Exercise 2 - "Smart lock"](Lab-4/Smart%20lock/)
