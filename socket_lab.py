"""
This program demonstrates two fundamental socket communication scenarios:
Part A: Intra-Process Communication (Using Threads)
Part B: Inter-Process Communication on Localhost (Using TCP Sockets)

Author: Sahil Shabbirali Haryani
Date: October 23, 2025
"""

import socket
import threading
import time
from multiprocessing import Process

# ==============================================================================
# PART A: INTRA-PROCESS COMMUNICATION USING THREADS
# ==============================================================================

def sender_thread(sock, message):
    """
    Sender thread function that sends a message through the socket.
    
    Args:
        sock: Socket object to send data through
        message: String message to send
    """
    try:
        print(f"[Thread A - Sender] Starting...")
        # Add a small delay to ensure receiver is ready
        time.sleep(0.5)
        
        # Send the message encoded as bytes
        sock.send(message.encode('utf-8'))
        print(f"[Thread A - Sender] Sent: '{message}'")
        
    except Exception as e:
        print(f"[Thread A - Sender] Error: {e}")
    finally:
        # Close the socket after sending
        sock.close()
        print(f"[Thread A - Sender] Socket closed")


def receiver_thread(sock):
    """
    Receiver thread function that receives and prints a message from the socket.
    
    Args:
        sock: Socket object to receive data from
    """
    try:
        print(f"[Thread B - Receiver] Starting...")
        print(f"[Thread B - Receiver] Waiting for message...")
        
        # Receive data (buffer size of 1024 bytes)
        data = sock.recv(1024)
        
        # Decode and print the received message
        message = data.decode('utf-8')
        print(f"[Thread B - Receiver] Received: '{message}'")
        
    except Exception as e:
        print(f"[Thread B - Receiver] Error: {e}")
    finally:
        # Close the socket after receiving
        sock.close()
        print(f"[Thread B - Receiver] Socket closed")


def part_a_intra_process_communication():
    """
    Demonstrates intra-process communication using socket pairs and threads.
    Creates two connected sockets and uses two threads to send and receive messages.
    """
    print("\n" + "="*70)
    print("PART A: INTRA-PROCESS COMMUNICATION (USING THREADS)")
    print("="*70 + "\n")
    
    try:
        # Create a pair of connected socket objects
        # socketpair() returns two sockets that are already connected
        sock1, sock2 = socket.socketpair()
        print("[Main] Socket pair created successfully")
        
        # Create Thread A (Sender) with sock1
        thread_a = threading.Thread(
            target=sender_thread, 
            args=(sock1, "Hello from Thread A"),
            name="Thread-A-Sender"
        )
        
        # Create Thread B (Receiver) with sock2
        thread_b = threading.Thread(
            target=receiver_thread, 
            args=(sock2,),
            name="Thread-B-Receiver"
        )
        
        # Start both threads
        thread_b.start()  # Start receiver first
        thread_a.start()  # Then start sender
        
        # Wait for both threads to complete
        thread_b.join()
        thread_a.join()
        
        print("\n[Main] Part A completed successfully!")
        
    except Exception as e:
        print(f"[Main] Error in Part A: {e}")


# ==============================================================================
# PART B: INTER-PROCESS COMMUNICATION ON LOCALHOST
# ==============================================================================

def tcp_server(host='127.0.0.1', port=65432):
    """
    TCP Server that listens for connections and receives messages.
    
    Args:
        host: IP address to bind to (default: localhost)
        port: Port number to bind to (default: 65432)
    """
    server_socket = None
    client_socket = None
    
    try:
        print(f"[Server Process] Starting TCP server...")
        
        # Create a TCP socket (SOCK_STREAM)
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # Set socket option to reuse address (helps avoid "Address already in use" errors)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        # Bind the socket to the address and port
        server_socket.bind((host, port))
        print(f"[Server Process] Bound to {host}:{port}")
        
        # Listen for incoming connections (backlog of 1)
        server_socket.listen(1)
        print(f"[Server Process] Listening for connections...")
        
        # Accept a connection (blocks until a client connects)
        client_socket, client_address = server_socket.accept()
        print(f"[Server Process] Connection accepted from {client_address}")
        
        # Receive data from the client (buffer size of 1024 bytes)
        data = client_socket.recv(1024)
        
        if data:
            message = data.decode('utf-8')
            print(f"[Server Process] Received message: '{message}'")
        else:
            print(f"[Server Process] No data received")
            
    except socket.error as e:
        if e.errno == 10048:  # Windows error code for "Address already in use"
            print(f"[Server Process] Error: Port {port} is already in use")
        else:
            print(f"[Server Process] Socket error: {e}")
    except Exception as e:
        print(f"[Server Process] Error: {e}")
    finally:
        # Clean up: close the client socket if it was created
        if client_socket:
            client_socket.close()
            print(f"[Server Process] Client socket closed")
        
        # Close the server socket
        if server_socket:
            server_socket.close()
            print(f"[Server Process] Server socket closed")


def tcp_client(host='127.0.0.1', port=65432, message="Hello from Process B"):
    """
    TCP Client that connects to the server and sends a message.
    
    Args:
        host: IP address to connect to (default: localhost)
        port: Port number to connect to (default: 65432)
        message: Message to send to the server
    """
    client_socket = None
    
    try:
        print(f"[Client Process] Starting TCP client...")
        
        # Add a small delay to ensure server is ready
        time.sleep(1)
        
        # Create a TCP socket
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # Connect to the server
        print(f"[Client Process] Connecting to {host}:{port}...")
        client_socket.connect((host, port))
        print(f"[Client Process] Connected successfully")
        
        # Send the message
        client_socket.send(message.encode('utf-8'))
        print(f"[Client Process] Sent: '{message}'")
        
    except ConnectionRefusedError:
        print(f"[Client Process] Error: Connection refused. Is the server running?")
    except socket.error as e:
        print(f"[Client Process] Socket error: {e}")
    except Exception as e:
        print(f"[Client Process] Error: {e}")
    finally:
        # Close the client socket
        if client_socket:
            client_socket.close()
            print(f"[Client Process] Socket closed")


def part_b_inter_process_communication():
    """
    Demonstrates inter-process communication using TCP sockets on localhost.
    Creates two processes: one for the server and one for the client.
    """
    print("\n" + "="*70)
    print("PART B: INTER-PROCESS COMMUNICATION ON LOCALHOST")
    print("="*70 + "\n")
    
    try:
        # Create server process
        server_process = Process(target=tcp_server, args=('127.0.0.1', 65432))
        
        # Create client process
        client_process = Process(target=tcp_client, args=('127.0.0.1', 65432, "Hello from Process B"))
        
        # Start the server process first
        print("[Main] Starting server process...")
        server_process.start()
        
        # Give server time to start and begin listening
        time.sleep(1)
        
        # Start the client process
        print("[Main] Starting client process...")
        client_process.start()
        
        # Wait for both processes to complete
        client_process.join()
        server_process.join()
        
        print("\n[Main] Part B completed successfully!")
        
    except Exception as e:
        print(f"[Main] Error in Part B: {e}")


# ==============================================================================
# MAIN PROGRAM
# ==============================================================================

def main():
    """
    Main function that runs both parts of the lab activity.
    """
    print("\n" + "="*70)
    print("SOCKET COMMUNICATION LAB - COMPUTER NETWORKS")
    print("="*70)
    
    try:
        # Execute Part A: Intra-Process Communication
        part_a_intra_process_communication()
        
        # Add a delay between parts for clarity
        time.sleep(1)
        
        # Execute Part B: Inter-Process Communication
        part_b_inter_process_communication()
        
        # Final summary
        print("\n" + "="*70)
        print("LAB ACTIVITY COMPLETED SUCCESSFULLY!")
        print("="*70)
        print("\nSummary:")
        print("✓ Part A: Demonstrated intra-process communication using threads")
        print("✓ Part B: Demonstrated inter-process communication using TCP sockets")
        print("\nAll sockets, threads, and processes have been properly closed.")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n[Main] Fatal error: {e}")


if __name__ == "__main__":
    # Ensure the script only runs when executed directly
    main()
