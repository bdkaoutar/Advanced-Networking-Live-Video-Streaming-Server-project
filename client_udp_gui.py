import socket
import cv2
import numpy as np
import threading
from tkinter import Tk, Label, Button, Entry, messagebox

MULTICAST_GROUP = "224.0.0.1"
PORT = 5000
AUTH_PORT = 5001
BUFFER_SIZE = 65507

client_socket = None
authenticated = False


def send_auth_code(auth_code):
    """Send the authentication code to the server."""
    global authenticated, client_socket

    if client_socket is None:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        client_socket.settimeout(5)
        print("Socket initialized.")

    try:
        print(f"Sending auth code {auth_code} to server...")
        client_socket.sendto(auth_code.encode(), ("127.0.0.1", AUTH_PORT))  # Replace <server_ip> with actual server IP

        response, _ = client_socket.recvfrom(1024)
        print(f"Received response from server: {response.decode()}")

        if response.decode() == "ACCESS_GRANTED":
            authenticated = True
            update_status("Authentification réussie. Préparation au flux vidéo...")
            threading.Thread(target=receive_video, daemon=True).start()
        else:
            update_status("Authentification échouée.")
    except Exception as e:
        update_status(f"Erreur : {e}")


def receive_video():
    """Receive and display video frames."""
    global client_socket
    while True:
        try:
            frame_size_data, _ = client_socket.recvfrom(4)
            frame_size = int.from_bytes(frame_size_data, 'big')

            frame_data = b""
            while len(frame_data) < frame_size:
                packet, _ = client_socket.recvfrom(BUFFER_SIZE)
                frame_data += packet

            nparr = np.frombuffer(frame_data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if frame is not None:
                cv2.imshow("Vidéo en direct", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        except Exception as e:
            print(f"Erreur de réception vidéo : {e}")
            break

    client_socket.close()
    cv2.destroyAllWindows()


def update_status(message):
    status_label.config(text=message)


def submit_code():
    user_code = code_entry.get().strip()
    threading.Thread(target=send_auth_code, args=(user_code,), daemon=True).start()


root = Tk()
root.title("Client de Streaming Vidéo")

status_label = Label(root, text="Statut : En attente", font=("Helvetica", 12))
status_label.pack(pady=10)

code_label = Label(root, text="Entrez le code d'authentification :", font=("Helvetica", 10))
code_label.pack(pady=5)

code_entry = Entry(root, width=30)
code_entry.pack(pady=5)

submit_button = Button(root, text="Valider", command=submit_code, width=25)
submit_button.pack(pady=5)

exit_button = Button(root, text="Quitter", command=root.quit, width=25)
exit_button.pack(pady=10)

root.mainloop()
