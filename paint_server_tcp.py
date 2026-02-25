#!/usr/bin/env python3
import socket
import json
import threading
import subprocess
import pywinauto
from pywinauto import mouse, keyboard
import win32gui
import win32con
import time

# Coordinates
# -------------------------
# Dynamic Window Coordinates
# -------------------------
WINDOW_X = 0
WINDOW_Y = 0

# These you MUST calibrate once using calibrate.py
CANVAS_OFFSET_X = 70
CANVAS_OFFSET_Y = 180

RECTANGLE_TOOL_OFFSET_X = 530
RECTANGLE_TOOL_OFFSET_Y = 85

TEXT_TOOL_OFFSET_X = 340
TEXT_TOOL_OFFSET_Y = 85

COLOR_BLUE_OFFSET_X = 965
COLOR_BLUE_OFFSET_Y = 85


paint_window = None

def send_response(conn, msg_id, result):
    conn.sendall(json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": result}).encode() + b'\n')

def handle_open_paint(conn, msg_id):
    global paint_window, WINDOW_X, WINDOW_Y

    subprocess.run(["taskkill", "/f", "/im", "mspaint.exe"], capture_output=True)
    time.sleep(1)

    subprocess.Popen(["mspaint.exe"])
    time.sleep(3)

    hwnd = win32gui.FindWindow(None, "Untitled - Paint") or \
           win32gui.FindWindow(None, "Untitled - Microsoft Paint")

    if hwnd:
        paint_window = hwnd
        win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(1)

        rect = win32gui.GetWindowRect(hwnd)
        WINDOW_X = rect[0]
        WINDOW_Y = rect[1]

        print("Window origin:", WINDOW_X, WINDOW_Y)

        send_response(conn, msg_id, {
            "content": [{"type": "text", "text": "Paint opened"}]
        })
    else:
        send_response(conn, msg_id, {
            "content": [{"type": "text", "text": "ERROR: Paint not found"}]
        })

#     global paint_window
#     if not paint_window:
#         send_response(conn, msg_id, {"content": [{"type": "text", "text": "ERROR: Paint not open"}]})
#         return
    
#     win32gui.SetForegroundWindow(paint_window)
#     time.sleep(0.5)
    
#     # Click Rectangle directly (no dropdown needed now)
#     mouse.click(coords=(RECTANGLE_IN_DROPDOWN_X, RECTANGLE_IN_DROPDOWN_Y))
#     time.sleep(0.3)
    
#     # Optional: select blue color
#     if args.get("color") == "blue":
#         mouse.click(coords=(COLOR_BLUE_X, COLOR_Y))
#         time.sleep(0.3)
    
#     # Draw rectangle
#     x, y = args.get("x", 300), args.get("y", 300)
#     w, h = args.get("width", 400), args.get("height", 200)
#     mouse.press(coords=(CANVAS_X + x, CANVAS_Y + y))
#     time.sleep(0.3)
#     mouse.release(coords=(CANVAS_X + x + w, CANVAS_Y + y + h))
    
#     send_response(conn, msg_id, {"content": [{"type": "text", "text": f"Drew {args.get('color', 'blue')} rectangle"}]})
def handle_draw_rectangle(conn, msg_id, args):
    global paint_window

    if not paint_window:
        send_response(conn, msg_id, {
            "content": [{"type": "text", "text": "ERROR: Paint not open"}]
        })
        return

    win32gui.SetForegroundWindow(paint_window)
    time.sleep(0.5)

    # Click rectangle tool
    mouse.click(coords=(
        WINDOW_X + RECTANGLE_TOOL_OFFSET_X,
        WINDOW_Y + RECTANGLE_TOOL_OFFSET_Y
    ))
    time.sleep(0.8)

    # Optional: Blue color
    if args.get("color") == "blue":
        mouse.click(coords=(
            WINDOW_X + COLOR_BLUE_OFFSET_X,
            WINDOW_Y + COLOR_BLUE_OFFSET_Y
        ))
        time.sleep(0.3)

    # Draw rectangle
    x = args.get("x", 300)
    y = args.get("y", 300)
    w = args.get("width", 400)
    h = args.get("height", 200)

    start_x = WINDOW_X + CANVAS_OFFSET_X + x
    start_y = WINDOW_Y + CANVAS_OFFSET_Y + y
    end_x = start_x + w
    end_y = start_y + h

    print("Drawing from:", start_x, start_y, "to", end_x, end_y)

    mouse.press(coords=(start_x, start_y))
    time.sleep(0.3)
    mouse.release(coords=(end_x, end_y))

    send_response(conn, msg_id, {
        "content": [{"type": "text", "text": "Rectangle drawn"}]
    })


def handle_add_text(conn, msg_id, args):
    global paint_window

    if not paint_window:
        send_response(conn, msg_id, {
            "content": [{"type": "text", "text": "ERROR: Paint not open"}]
        })
        return

    win32gui.SetForegroundWindow(paint_window)
    time.sleep(0.5)

    # Activate text tool using keyboard (more reliable than clicking icon)
    keyboard.send_keys("t")
    time.sleep(0.8)

    x = args.get("x", 500)
    y = args.get("y", 400)
    text = args.get("text", "Agentic AI")

    start_x = WINDOW_X + CANVAS_OFFSET_X + x
    start_y = WINDOW_Y + CANVAS_OFFSET_Y + y

    # IMPORTANT: Drag to create text box
    mouse.press(coords=(start_x, start_y))
    time.sleep(0.3)
    mouse.release(coords=(start_x + 300, start_y + 100))
    time.sleep(0.5)

    # Now type
    keyboard.send_keys(text, with_spaces=True)
    time.sleep(0.5)

    send_response(conn, msg_id, {
        "content": [{"type": "text", "text": f"Added text '{text}'"}]
    })


def handle_client(conn):
    buffer = b''
    while True:
        data = conn.recv(4096)
        if not data:
            break
        buffer += data
        while b'\n' in buffer:
            line, buffer = buffer.split(b'\n', 1)
            try:
                msg = json.loads(line.decode())
                method = msg.get("method")
                msg_id = msg.get("id")
                params = msg.get("params", {})
                
                if method == "initialize":
                    send_response(conn, msg_id, {"protocolVersion": "2024-11-05", "capabilities": {}, "serverInfo": {"name": "paint-server", "version": "1.0"}})
                elif method == "tools/list":
                    tools = [
                        {"name": "open_paint", "description": "Open Paint", "inputSchema": {"type": "object"}},
                        {"name": "draw_rectangle", "description": "Draw rectangle", "inputSchema": {"type": "object", "properties": {"x": {"type": "integer"}, "y": {"type": "integer"}, "width": {"type": "integer"}, "height": {"type": "integer"}, "color": {"type": "string"}}}},
                        {"name": "add_text", "description": "Add text", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "x": {"type": "integer"}, "y": {"type": "integer"}}}}
                    ]
                    send_response(conn, msg_id, {"tools": tools})
                elif method == "tools/call":
                    name = params.get("name")
                    args = params.get("arguments", {})
                    if name == "open_paint":
                        handle_open_paint(conn, msg_id)
                    elif name == "draw_rectangle":
                        handle_draw_rectangle(conn, msg_id, args)
                    elif name == "add_text":
                        handle_add_text(conn, msg_id, args)
            except Exception as e:
                print(f"Error: {e}")

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("localhost", 9999))
    server.listen(1)
    print("TCP Server running on localhost:9999")
    print("Waiting for client...")
    
    conn, addr = server.accept()
    print(f"Client connected from {addr}")
    handle_client(conn)
    conn.close()

if __name__ == "__main__":
    main()