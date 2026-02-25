"""
Calibration Helper for Classic Paint MCP
Run this to find exact screen coordinates for your setup
"""
import time
import win32api
import win32gui
import sys

def get_mouse_pos():
    """Get current mouse position"""
    return win32api.GetCursorPos()

def get_window_info():
    """Get foreground window info"""
    hwnd = win32gui.GetForegroundWindow()
    text = win32gui.GetWindowText(hwnd)
    rect = win32gui.GetWindowRect(hwnd)
    return {
        "handle": hwnd,
        "title": text,
        "rect": rect,
        "width": rect[2] - rect[0],
        "height": rect[3] - rect[1]
    }

print("="*70)
print("CLASSIC PAINT COORDINATE CALIBRATION")
print("="*70)
print("\nInstructions:")
print("1. Open Paint manually (type 'mspaint' in Start menu)")
print("2. Position this terminal so you can see both terminal and Paint")
print("3. Hover over each location mentioned below and note the coordinates")
print("4. Press Ctrl+C to stop capturing")
print("="*70)

print("\nTarget locations to capture (Classic Paint has TOP toolbar):")
print("- A: Rectangle tool (in top toolbar, looks like a rectangle icon)")
print("- B: Text tool (A button in top toolbar)")
print("- C: Blue color (in color palette at bottom or top)")
print("- D: Canvas area top-left (white drawing area)")
print("- E: Canvas area center")
print("="*70)

print("\nCapturing... (Move mouse to targets)")
print(f"{'Time':<10} {'X':<6} {'Y':<6} {'Window Title':<30}")
print("-"*70)

try:
    while True:
        x, y = get_mouse_pos()
        win_info = get_window_info()
        title = win_info['title'][:28] if win_info['title'] else "N/A"
        print(f"{time.strftime('%H:%M:%S'):<10} {x:<6} {y:<6} {title:<30}", end="\r")
        time.sleep(0.1)

except KeyboardInterrupt:
    final_x, final_y = get_mouse_pos()
    win_info = get_window_info()

    print("\n\n" + "="*70)
    print("FINAL POSITION CAPTURED:")
    print("="*70)
    print(f"Screen Coordinates: ({final_x}, {final_y})")
    print(f"Window: {win_info['title']}")
    print(f"Window Rect: {win_info['rect']}")
    print(f"Window Size: {win_info['width']}x{win_info['height']}")
    print("="*70)
    print("\nUpdate these values in paint_mcp_server.py:")
    print(f"  WINDOW_X = {win_info['rect'][0]}")
    print(f"  WINDOW_Y = {win_info['rect'][1]}")
    print(f"  CANVAS_OFFSET_X = {win_info['rect'][0] + 50}")
    print(f"  CANVAS_OFFSET_Y = {win_info['rect'][1] + 150}  # Account for top toolbar")
    print(f"  RECTANGLE_TOOL_X = [Your measured X for rectangle tool]")
    print(f"  RECTANGLE_TOOL_Y = [Your measured Y for rectangle tool]")
    print(f"  TEXT_TOOL_X = [Your measured X for text tool]")
    print(f"  TEXT_TOOL_Y = [Your measured Y for text tool]")
    print("="*70)
