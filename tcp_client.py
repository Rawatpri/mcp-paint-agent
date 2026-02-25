#!/usr/bin/env python3
import socket
import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# ------------------------------
# JSON RPC helper
# ------------------------------
def send_recv(sock, msg):
    sock.sendall(json.dumps(msg).encode() + b'\n')
    buffer = b''
    while b'\n' not in buffer:
        buffer += sock.recv(4096)
    line, _ = buffer.split(b'\n', 1)
    return json.loads(line.decode())


def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: Set GEMINI_API_KEY in .env")
        return

    # ------------------------------
    # Connect to MCP Server
    # ------------------------------
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(("localhost", 9999))
    print("✅ Connected to MCP server")

    # Initialize
    send_recv(sock, {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "paint-agent", "version": "1.0"}
        }
    })

    # Get tools dynamically
    tools_resp = send_recv(sock, {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    })

    tools = tools_resp.get("result", {}).get("tools", [])
    print("🛠 Available tools:", [t["name"] for t in tools])

    # Convert MCP tools to Gemini declarations
    declarations = [
        {
            "name": t["name"],
            "description": t["description"],
            "parameters": t["inputSchema"]
        }
        for t in tools
    ]

    # ------------------------------
    # Gemini Agent Setup
    # ------------------------------
    client = genai.Client(api_key=api_key)

    chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are an autonomous agent controlling Microsoft Paint.\n"
                "You MUST use tools to complete drawing tasks.\n"
                "Never describe actions in text.\n"
                "Always call tools step-by-step.\n"
                "First open Paint if not open.\n"
                "Then draw shapes.\n"
                "Then add text if requested."
            ),
            tools=[{"function_declarations": declarations}],
            temperature=0
        )
    )

    # User request (can change this freely now)
    user_prompt = "Open Paint, draw a blue rectangle and write 'Agentic AI' inside it."

    response = chat.send_message(user_prompt)

    msg_id = 3

    # ------------------------------
    # Autonomous Tool Loop
    # ------------------------------
    while response.function_calls:
        for fc in response.function_calls:
            print(f"\n🔧 Agent calling: {fc.name}({fc.args})")

            rpc_response = send_recv(sock, {
                "jsonrpc": "2.0",
                "id": msg_id,
                "method": "tools/call",
                "params": {
                    "name": fc.name,
                    "arguments": fc.args or {}
                }
            })

            msg_id += 1

            result_text = rpc_response.get("result", {}).get(
                "content", [{}]
            )[0].get("text", str(rpc_response))

            print(f"✅ Tool result: {result_text}")

            # Send result back to model
            response = chat.send_message(
                types.Part.from_function_response(
                    name=fc.name,
                    response={"result": result_text}
                )
            )

    print("\n🤖 Final Response:", response.text)
    sock.close()


if __name__ == "__main__":
    main()
