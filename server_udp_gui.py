import cv2
import socket
import threading
import random
import string
from tkinter import Tk, Label, Button, messagebox

# Configuration
MULTICAST_GROUP = "224.0.0.1"
PORT = 5000
AUTH_PORT = 5001
BUFFER_SIZE = 65507
access_code = None
authenticated_clients = set()
sock = None
streaming = False


def generate_access_code(length=6):
    """Generate a random access code."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))


def handle_authentication():
    global access_code
    auth_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    auth_sock.bind(("127.0.0.1", AUTH_PORT))

    print(f"Authentication server running on port {AUTH_PORT}...")

    while True:
        try:
            message, client_address = auth_sock.recvfrom(BUFFER_SIZE)
            print(f"Received message: {message.decode()} from {client_address}")

            if message.decode() == access_code:
                authenticated_clients.add(client_address)
                auth_sock.sendto(b"ACCESS_GRANTED", client_address)
                print(f"Client {client_address} authenticated.")
            else:
                auth_sock.sendto(b"ACCESS_DENIED", client_address)
                print(f"Client {client_address} failed authentication.")
        except Exception as e:
            print(f"Authentication error: {e}")


def stream():
    """Stream video frames to authenticated clients."""
    global streaming, sock
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Erreur", "Impossible d'accéder à la caméra.")
        return

    while streaming:
        ret, frame = cap.read()
        if not ret:
            print("Erreur de capture vidéo.")
            break

        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (640, 480))
        _, encoded = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 50])
        byte_data = encoded.tobytes()
        size_header = len(byte_data).to_bytes(4, 'big')

        for client in list(authenticated_clients):
            try:
                sock.sendto(size_header, client)
                for i in range(0, len(byte_data), BUFFER_SIZE):
                    sock.sendto(byte_data[i:i + BUFFER_SIZE], client)
            except Exception as e:
                print(f"Error sending to client {client}: {e}")
                authenticated_clients.remove(client)

    cap.release()


def start_streaming():
    """Start the video streaming."""
    global streaming, sock, access_code
    if streaming:
        messagebox.showinfo("Info", "Le streaming est déjà en cours.")
        return

    try:
        access_code = generate_access_code()
        print(f"Access Code: {access_code}")
        messagebox.showinfo("Access Code", f"Access Code: {access_code}")

        if sock is None:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        threading.Thread(target=handle_authentication, daemon=True).start()
        streaming = True
        threading.Thread(target=stream, daemon=True).start()
        status_label.config(text="Statut : Diffusion en cours")
    except Exception as e:
        messagebox.showerror("Erreur", f"Erreur lors du démarrage du streaming : {e}")


def stop_streaming():
    """Stop the video streaming."""
    global streaming, sock, authenticated_clients
    if not streaming:
        messagebox.showinfo("Info", "Le streaming est déjà arrêté.")
        return

    streaming = False
    authenticated_clients.clear()
    status_label.config(text="Statut : Diffusion arrêtée")
    if sock:
        try:
            sock.close()
        except Exception as e:
            print(f"Erreur lors de la fermeture du socket : {e}")
        sock = None


# Tkinter UI
root = Tk()
root.title("Serveur de Streaming Vidéo")

status_label = Label(root, text="Statut : En attente", font=("Helvetica", 12))
status_label.pack(pady=10)

start_button = Button(root, text="Démarrer le streaming", command=start_streaming, width=25)
start_button.pack(pady=5)

stop_button = Button(root, text="Arrêter le streaming", command=stop_streaming, width=25)
stop_button.pack(pady=5)

exit_button = Button(root, text="Quitter", command=root.quit, width=25)
exit_button.pack(pady=10)

root.mainloop()
