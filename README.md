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
│   ├── Exercise1/
│   │   ├── ...
│   │   └── README.md
│   │
│   └── Exercise2/
│   │   ├── ...
│   │   └── README.md
│   │ 
│   ├── Exercise3/
│   │   ├── ...
│   │   └── README.md
│   │
│   ├── Exercise4/
│   │   ├── ...
│   │   └── README.md
│   │
│   └── Exercise5/
│       ├── ...
│       └── README.md
│
├── Lab-2/
│   ├── Exercise1/
│   └── Exercise2/
│
├── Lab-3/
│   ├── Exercise1/
│   └── Exercise2/
│
├── Lab-4/
│   ├── Exercise1/
│   └── Exercise2/
│
└── README.md
```

*The structure above is illustrative and may differ from the actual repository.*

## Exercises

Each exercise folder contains the resources needed to understand and reproduce its solution.

Depending on the nature of the task, you may find:

- **Source code:** Python scripts or other code developed to automate the analysis or solve the exercise.
- **Wireshark analysis:** A schematic guide describing the filters, packets, fields, and analysis steps used to obtain the solution.
- **TShark commands:** Commands used to extract and analyze relevant information from network captures.
- **Solution documentation:** Explanations of the approach, the reasoning behind the solution, and the final result.

When an exercise requires packet inspection, the documentation focuses on the relevant steps rather than simply providing the final answer. This makes it easier to reproduce the analysis independently.

## Tools and Technologies

The exercises make use of different tools and technologies, including:

- **Python** – scripting, automation, and network traffic analysis.
- **Wireshark** – graphical packet inspection and protocol analysis.
- **TShark** – command-line packet analysis and filtering.
- **Networking and security protocols** – TCP/IP, TLS, HTTPS, QUIC, WPA2, Bluetooth Low Energy (BLE), and others.

## How to Use This Repository

1. Navigate to the folder corresponding to the exercise you are interested in.
2. Read the exercise documentation to understand the objective and the proposed solution.
3. Check the source code and install any required dependencies.
4. Follow the documented commands and analysis steps to reproduce the results.

**Note:** Some exercises require the original network capture files (`.pcap` / `.pcapng`) or other input files. These should be placed in the appropriate exercise folder before running the scripts.

## Exercises

### Lab 1

- [Exercise 1 - "TCP: line-based server"](Lab-1/TCP%3A%20line-based%20server/)
- [Exercise 2 - "HTTP: mini API"](Lab1-1/HTTP%3A%20mini%20API/)
- [Exercise 3 - "HTTPS: TLS, session and mTLS"](Lab-1/HTTPS%3A%20TLS%2C%20session%20and%20mTLS/)
- [Exercise 4 - "HTTP/3: QUIC"](Lab1-1/HTTP3%3A%20QUIC/)
- [Exercise 5 - "Onion: hidden service"](Lab-1/Onion%3A%20hidden%20service/)

### Lab 2

- [Exercise 1 - "Who is behind the NAT?"](Lab-2/Exercise1/)
- [Exercise 2 - "Which app is calling home?"](Lab-2/Exercise2/)

### Lab 3

- [Exercise 1 - "Crack the office Wi-Fi"](Lab-3/Exercise1/)
- [Exercise 2 - "Key reinstallation"](Lab-3/Exercise2/)

### Lab 4

- [Exercise 1 - "GATT log"](Lab-4/Exercise1/)
- [Exercise 2 - "Smart lock"](Lab-4/Exercise2/)
