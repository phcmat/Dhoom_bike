# gyro_test.py
import socket

# Use 5006 to match your current game configuration
PORT = 5006

# Create the socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Allow the port to be reused immediately after closing
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

try:
    sock.bind(("0.0.0.0", PORT))
    print(f"Listening on UDP port {PORT}...")
    print("Start HyperIMU on your phone and point it to this IP.")
    print("Press Ctrl+C to stop.\n")

    while True:
        try:
            # Buffer size 2048 is plenty for IMU data strings
            data, addr = sock.recvfrom(2048)
            msg = data.decode("utf-8", errors="ignore").strip()
            
            # Print the raw data coming from the phone
            print(f"[{addr[0]}] {msg}")
            
        except UnicodeDecodeError:
            print("Received non-UTF8 data")
            
except KeyboardInterrupt:
    print("\nStopping test script...")

except Exception as e:
    print(f"Error: {e}")

finally:
    print("Closing socket...")
    sock.close()