# 📡 Live Video Streaming Server – UDP Multiclient Streaming with Authentication

A real-time video streaming system built using **Python, UDP sockets, OpenCV, Tkinter, and JPEG compression**.  
The project implements a complete architecture where a server captures video from a webcam and streams it live to multiple authenticated clients with **minimal latency**.

> Based on my networking course project: *Serveur de Streaming Vidéo en Direct* (2024)  
> Authors: Hala Rami, Samya Habib, Kaoutar Boudribil

---

## Project Goals

This project aims to build a functional real-time video streaming system capable of:

- Capturing live video from a webcam  
- Compressing frames for bandwidth optimization  
- Transmitting video frames via **UDP** for low latency  
- Handling **multiple simultaneous clients**  
- Securing access using an authentication code  
- Displaying the received video in real time on the client side  

These features combine networking, image processing, concurrency, GUI design, and communication protocols.

---

## System Architecture

### 1. **Streaming Server**
Responsible for:

- Capturing video using **OpenCV**
- Compressing frames with **JPEG encoding**
- Broadcasting video via **UDP**
- Authenticating clients through a randomly generated code
- Managing active client connections
- Providing a GUI (Tkinter) to start/stop streaming

### 2. **Video Client**
Responsible for:

- Sending the authentication code to the server
- Receiving and reconstructing video frames
- Displaying video in real time (OpenCV)
- Providing a GUI for user interaction

---

## Authentication Flow

1. Server generates a **random 6-character code**  
2. Code is shown in the server GUI  
3. Clients must enter the correct code  
4. Server grants access and begins transmission  
5. Only authenticated clients receive video

Authentication logic is implemented in `handle_authentication()` on the server and `send_auth_code()` on the client.

---

## Technologies Used

| Component | Technology |
|----------|------------|
| Video capture | OpenCV |
| Frame encoding | JPEG compression |
| Transport layer | UDP sockets |
| Multiclient handling | UDP broadcast + threading |
| GUI | Tkinter |
| Frame reconstruction | NumPy + OpenCV |

---

## Project Structure

```
/project-root
│
├── server_udp_gui.py # Streaming server with GUI
├── client_udp_gui.py # Client with GUI and video decoding
├── client2.py # Alternative client version
└── README.md
```

## How It Works

### Server Side (`server_udp_gui.py`)
- Captures webcam frames with `cv2.VideoCapture(0)`
- Resizes & compresses frames using JPEG
- Sends:
  - First: the frame size (4 bytes)
  - Then: the frame data (split into UDP packets)

- Handles:
  - Authentication via `AUTH_PORT`
  - Multiclient streaming via UDP
  - GUI: start/stop/exit

### Client Side (`client_udp_gui.py`)
- Sends authentication code  
- On success: listens for incoming frames  
- Reconstructs frames using:
  ```python
  np.frombuffer(...)
  cv2.imdecode(...)
  ```
- Displays video using cv2.imshow()
- GUI: enter auth code + connection status

## Performance & Testing

Based on test results:
- Low latency thanks to UDP
- Multiple clients successfully streamed simultaneously
- Video quality remained acceptable with JPEG compression
- Packet loss was manageable with chunk-based transmission
- System remained stable during real-time tests

## How to Run
### Start the server
  ```python
  python server_udp_gui.py
  ```
- Press “Démarrer le streaming”
- Note the authentication code

### Start a client
  ```python
  python client_udp_gui.py
  ```
- Enter the authentication code
- Video begins if access is granted

### Stop streaming

- Press “Arrêter le streaming” on the server

## Limitations / Future Improvements

- Add AES encryption for secure video transmission
- More resilient error handling for packet loss
- Switch to TCP-based fallback mode for reliability
- Integrate H.264 or H.265 encoding for better compression
- Add a web-based client (HTML5 + WebSockets)

## References

- OpenCV Documentation: https://docs.opencv.org/
- Real Python – Python Sockets: https://realpython.com/python-sockets/

## Authors

- Hala Rami
- Samya Habib
- Kaoutar Boudribila
