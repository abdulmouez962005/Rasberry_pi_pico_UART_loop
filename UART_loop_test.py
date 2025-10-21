# uart_terminal_bridge.py
from machine import UART, Pin
import time
import sys

# --- CONFIG ---
BAUD = 115200
POLL_DELAY = 0.05   # seconds between polls
# --------------

# Initialize UARTs
uart0 = UART(0, BAUD, tx=Pin(0), rx=Pin(1))   # GP0 TX, GP1 RX
uart1 = UART(1, BAUD, tx=Pin(4), rx=Pin(5))   # GP4 TX, GP5 RX

def flush_uart(u):
    """Read and return all currently available bytes (decoded), or ''."""
    if u.any():
        data = u.read()
        try:
            return data.decode('utf-8', 'ignore')
        except:
            return str(data)
    return ""

def print_help():
    print("\nCommands:")
    print("  1) send0  -> Send text from Terminal -> UART0 (appears on UART1)")
    print("  2) send1  -> Send text from Terminal -> UART1 (appears on UART0)")
    print("  3) read   -> Read any pending data from both UARTs")
    print("  4) monitor-> Enter realtime monitor: prints incoming UART data continuously")
    print("  5) exit   -> Quit\n")

def send_to_uart(u, text):
    if not isinstance(text, bytes):
        text = text.encode('utf-8')
    u.write(text)
    # ensure newline for receivers expecting line endings
    if not text.endswith(b'\n'):
        u.write(b'\r\n')

def interactive():
    print("UART Terminal Bridge (UART0 <--> UART1 loopback)")
    print("Wiring: GP0->GP5 and GP4->GP1 (cross-connect).")
    print(f"Baud: {BAUD}\n")
    print_help()

    try:
        while True:
            # First, print any incoming data (non-blocking)
            s0 = flush_uart(uart0)
            if s0:
                print("[UART0 RECV]:", s0.strip())

            s1 = flush_uart(uart1)
            if s1:
                print("[UART1 RECV]:", s1.strip())

            # Prompt user for command
            cmd = input("Enter command (1-send0,2-send1,3-read,4-monitor,5-exit,help): ").strip().lower()

            if cmd in ("help", "h"):
                print_help()
                continue

            if cmd in ("1", "send0"):
                text = input("Type text to send to UART0 -> UART1 : ")
                send_to_uart(uart0, text)
                print("SENT -> UART0:", text)

            elif cmd in ("2", "send1"):
                text = input("Type text to send to UART1 -> UART0 : ")
                send_to_uart(uart1, text)
                print("SENT -> UART1:", text)

            elif cmd in ("3", "read"):
                # drain both buffers
                s0 = flush_uart(uart0)
                s1 = flush_uart(uart1)
                print("UART0:", s0.strip() if s0 else "<no data>")
                print("UART1:", s1.strip() if s1 else "<no data>")

            elif cmd in ("4", "monitor"):
                print("Entering realtime monitor. Press Ctrl+C to stop monitor.")
                try:
                    while True:
                        s0 = flush_uart(uart0)
                        if s0:
                            print("[UART0 RECV]:", s0.strip())
                        s1 = flush_uart(uart1)
                        if s1:
                            print("[UART1 RECV]:", s1.strip())
                        time.sleep(POLL_DELAY)
                except KeyboardInterrupt:
                    print("\nExited monitor.")

            elif cmd in ("5", "exit"):
                print("Exiting. Cleaning up UARTs...")
                break

            else:
                print("Unknown command. Type 'help' to see options.")

    finally:
        try:
            uart0.deinit()
            uart1.deinit()
        except:
            pass
        print("UARTs deinitialized. Goodbye.")
        # avoid leaving REPL in weird state
        time.sleep(0.2)

if __name__ == "__main__":
    interactive()
