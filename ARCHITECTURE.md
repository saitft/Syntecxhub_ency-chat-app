# System Architecture & Design

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      NETWORK LAYER (TCP)                    │
│                     (Encrypted Messages)                     │
└────────┬──────────────────────────────────────────────────┬─┘
         │                                                    │
     ┌───┴─────────────────┐                  ┌──────────────┴───────────┐
     │                     │                  │                          │
┌────▼────────┐      ┌─────▼─────┐      ┌────▼────────┐      ┌─────────▼─────┐
│ ChatClient  │      │ ChatClient │      │ ChatClient  │      │  ChatServer   │
│   (Alice)   │      │   (Bob)    │      │  (Charlie)  │      │               │
└────┬────────┘      └─────┬──────┘      └────┬───────┘      └────┬──────────┘
     │                     │                   │                   │
     │                ┌────▼──────┐            │                   │
     │                │ Receive   │            │                   │
     │                │ Thread    │            │                   │
     │                └──────┬────┘            │                   │
     │                       │                 │                   │
     └───────────────────────┼─────────────────┼───────────────────┘
                             │                 │
                    ┌────────▼─────────┐      │
                    │ Encryption       │      │
                    │ Manager          │      │
                    │ (AES-256-CBC)    │      │
                    └──────────────────┘      │
                                              │
                                    ┌─────────▼─────────┐
                                    │ Client Handler    │
                                    │ Thread (per client)
                                    └───────────────────┘
```

## Sequence Diagram - Message Flow

```
Alice          Server              Bob
  │              │                  │
  ├─ Connect ───>│                  │
  │ (username)   │                  │
  │              ├─ Create thread ─>│
  │              │                  │
  │              │ Broadcast: Alice │
  │              │    joined <─────>│ Receive
  │              │                  │
  ├─ Encrypt ───>│ Decrypt ────┐    │
  │   Message    │             │    │
  │              │    Re-encrypt    │
  │              │    with new IV   │
  │              ├─ Broadcast ─────>│ Display
  │              │                  │
  │              │<─ Encrypt ────── │ Reply
  │              │ Decrypt ────┐    │
  │              │             │    │
  │<─ Display ───┤ Re-encrypt  │    │
  │    Message   │ with new IV │    │
  │              │             │    │
  ├─ Quit ───────>│             │    │
  │              ├─ Broadcast ──────>│ Receive:
  │              │   Alice left      │ Alice left
  │              │                  │
  Close          Close            Close
```

## Client-Server Communication Protocol

```
CLIENT SIDE                      SERVER SIDE
═══════════════════════════════════════════════════════

① User types message
   ↓
② Encryption Manager
   - Generate random IV
   - Pad plaintext
   - AES-256 encrypt
   ↓
③ Create TCP packet
   [4-byte length][IV + Ciphertext]
   ↓
④ Send via socket ────────────► ⓐ Listen socket
                                 ↓
                              ⓑ Parse 4-byte length
                                 ↓
                              ⓒ Read encrypted data
                                 ↓
                              ⓓ Decryption Manager
                                 - Extract IV
                                 - AES-256 decrypt
                                 - Unpad plaintext
                                 ↓
                              ⓔ Log message
                                 ↓
                              ⓕ Broadcast to all
                                 clients
                                 ↓
                              ⓖ For each client:
                                 - Generate new IV
                                 - Pad plaintext
                                 - AES-256 encrypt
                                 - Create TCP packet
                                 - Send
⑤ Receive thread ◄─────────────── ⓗ [4-byte length]
                                 [IV + Ciphertext]
⑥ Parse 4-byte length
   ↓
⑦ Read encrypted data
   ↓
⑧ Decryption Manager
   - Extract IV
   - AES-256 decrypt
   - Unpad plaintext
   ↓
⑨ Display to user
```

## Thread Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     SERVER PROCESS                      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │         Main Thread                              │  │
│  │  ├─ Create listening socket on port 5000        │  │
│  │  ├─ Loop: Accept client connections             │  │
│  │  └─ For each client → spawn handler thread      │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │     Client Handler Thread 1 (Alice)              │  │
│  │  ├─ Receive username                            │  │
│  │  ├─ Register client in shared dict              │  │
│  │  ├─ Loop:                                       │  │
│  │  │  ├─ Receive encrypted message               │  │
│  │  │  ├─ Decrypt message                         │  │
│  │  │  └─ Broadcast to other clients              │  │
│  │  └─ Cleanup on disconnect                      │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │     Client Handler Thread 2 (Bob)                │  │
│  │  ├─ Receive username                            │  │
│  │  ├─ Register client in shared dict              │  │
│  │  ├─ Loop:                                       │  │
│  │  │  ├─ Receive encrypted message               │  │
│  │  │  ├─ Decrypt message                         │  │
│  │  │  └─ Broadcast to other clients              │  │
│  │  └─ Cleanup on disconnect                      │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│                    ... more threads                     │
│                                                         │
├─────────────────────────────────────────────────────────┤
│  Shared Resources (Protected by Lock)                   │
│  ├─ clients_dict: {client_id: (socket, addr, name)}   │
│  └─ client_lock: threading.Lock()                      │
└─────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────┐
│                    CLIENT PROCESS                       │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │         Main Thread                              │  │
│  │  ├─ Connect to server                           │  │
│  │  ├─ Send username                              │  │
│  │  ├─ Spawn receive thread                       │  │
│  │  └─ Loop: Read user input → send messages      │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │         Receive Thread                           │  │
│  │  ├─ Loop:                                       │  │
│  │  │  ├─ Wait for data from server              │  │
│  │  │  ├─ Read 4-byte length                     │  │
│  │  │  ├─ Read encrypted message                 │  │
│  │  │  ├─ Decrypt message                        │  │
│  │  │  └─ Display to user                        │  │
│  │  └─ Cleanup on disconnect                     │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
├─────────────────────────────────────────────────────────┤
│  Shared Resources (No locking needed)                   │
│  ├─ socket: Connected socket to server                │
│  ├─ encryption: EncryptionManager instance            │
│  └─ connected: Boolean flag                           │
└─────────────────────────────────────────────────────────┘
```

## Data Flow - Encryption Pipeline

```
┌───────────────────────────────────────────────────────────┐
│                    INPUT PLAINTEXT                        │
│                    "Hello Bob!"                           │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌─────────────────────────────┐
         │  1. Generate Random IV      │
         │     (os.urandom(16))        │
         │  IV = a1b2c3d4...e5f6      │
         └──────────┬──────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │  2. PKCS7 Padding           │
         │     Block Size: 16 bytes    │
         │  Input:  "Hello Bob!"(10)   │
         │  Output: [10 bytes + 6×0x06]│
         └──────────┬──────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │  3. AES-256-CBC Encrypt     │
         │     Key: 32 bytes (256 bit) │
         │     Mode: CBC (chaining)    │
         │     Output: Ciphertext      │
         └──────────┬──────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │  4. Combine IV + Ciphertext │
         │  Result: [IV|Ciphertext]    │
         │  Total: ~32 bytes           │
         └──────────┬──────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │  5. Create Length Header    │
         │     4-byte big-endian       │
         │  Header: 0x00000020 (32)    │
         └──────────┬──────────────────┘
                    │
                    ▼
     ┌──────────────────────────────────┐
     │   OUTPUT ON WIRE                 │
     │ [0x00000020][32 encrypted bytes] │
     └──────────────────────────────────┘
```

## Decryption Pipeline (Reverse)

```
     ┌──────────────────────────────────┐
     │   INPUT ON WIRE                  │
     │ [0x00000020][32 encrypted bytes] │
     └──────────────────┬───────────────┘
                        │
                        ▼
         ┌─────────────────────────────┐
         │  1. Parse Length Header     │
         │     Extract: 32 (0x00000020)│
         └──────────┬──────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │  2. Read Encrypted Data     │
         │     32 bytes total          │
         └──────────┬──────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │  3. Extract IV              │
         │     First 16 bytes          │
         │  IV = a1b2c3d4...e5f6      │
         └──────────┬──────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │  4. Extract Ciphertext      │
         │     Remaining 16 bytes      │
         └──────────┬──────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │  5. AES-256-CBC Decrypt     │
         │     Key: 32 bytes           │
         │     IV: Extracted           │
         │     Output: Padded plaintext│
         └──────────┬──────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │  6. Remove PKCS7 Padding    │
         │     Check last byte (0x06)  │
         │     Remove 6 padding bytes  │
         └──────────┬──────────────────┘
                    │
                    ▼
┌──────────────────────────────────────┐
│        OUTPUT PLAINTEXT              │
│        "Hello Bob!"                  │
└──────────────────────────────────────┘
```

## State Diagram - Client Lifecycle

```
┌─────────────┐
│  CREATED    │
│  (init)     │
└──────┬──────┘
       │ connect()
       ▼
┌─────────────────────────────────┐
│  CONNECTING                     │
│  ├─ Create socket              │
│  ├─ Resolve server address     │
│  └─ Connect to server          │
└──────┬──────┬───────────────────┘
       │      │ [error]
       │      └─────────┐
       │ [success]      │
       ▼                │
┌──────────────────────────┐
│  CONNECTED               │
│  ├─ Send username        │
│  ├─ Start receive thread │
│  └─ Mark as connected   │
└──────┬──────────────────┘
       │ interactive_chat()
       ▼
┌──────────────────────────┐
│  RUNNING                 │
│  ├─ Read user input     │
│  ├─ Encrypt + send      │
│  └─ Receive + decrypt   │
└──────┬──────────────────┘
       │ [quit] or [error]
       ▼
┌──────────────────────────┐
│  DISCONNECTED            │
│  ├─ Close socket        │
│  ├─ Log disconnection   │
│  └─ Exit                │
└──────────────────────────┘
```

## State Diagram - Server Lifecycle

```
┌─────────────┐
│  CREATED    │
│  (init)     │
└──────┬──────┘
       │ start()
       ▼
┌──────────────────────────┐
│  INITIALIZING            │
│  ├─ Create socket        │
│  ├─ Set socket options   │
│  └─ Bind to port         │
└──────┬───────────────────┘
       │ [error]
       │ ├─ Exception
       │ └─ Shutdown
       │
       │ [success]
       ▼
┌──────────────────────────┐
│  LISTENING               │
│  ├─ Listen for clients   │
│  ├─ Main accept loop     │
│  └─ Spawn client threads │
└──────┬──────────────────┘
       │ [Ctrl+C] or [error]
       ▼
┌──────────────────────────┐
│  SHUTTING_DOWN           │
│  ├─ Close all clients    │
│  ├─ Close server socket  │
│  └─ Log shutdown         │
└──────────────────────────┘
```

## Resource Allocation & Cleanup

```
CLIENT CREATION:
  ├─ Socket created (OS file descriptor)
  ├─ Encryption manager (small object ~1KB)
  ├─ Receive thread (OS thread)
  ├─ Logger instance (small object)
  └─ Buffer for messages (~4KB)

CLIENT CLEANUP (on disconnect):
  ├─ Socket closed → freed by OS
  ├─ Thread terminated → joined
  ├─ Encryption manager → garbage collected
  ├─ Logger instance → garbage collected
  └─ Buffers → freed


SERVER RESOURCES:
  ├─ Listening socket (1)
  ├─ One thread per client (default max 50)
  ├─ One lock (shared)
  ├─ Client dictionary (max 50 entries)
  └─ Encryption manager (1 shared instance)

MEMORY ESTIMATE:
  Per-Client: ~50KB
  Server Base: ~2MB
  Maximum (50 clients): ~2.5MB
```

## Error Handling Flow

```
CLIENT ERROR HANDLING:
  ├─ Socket Error
  │  ├─ Log error
  │  ├─ Set connected = False
  │  └─ Cleanup socket
  │
  ├─ Decryption Error
  │  ├─ Log "Decryption error"
  │  ├─ Continue (skip message)
  │  └─ No disconnect
  │
  ├─ Network Timeout
  │  ├─ Log timeout
  │  ├─ Set connected = False
  │  └─ Exit receive loop
  │
  └─ Keyboard Interrupt (Ctrl+C)
     ├─ Log "Interrupted"
     ├─ Call disconnect()
     └─ Exit gracefully

SERVER ERROR HANDLING:
  ├─ Bind Error (port in use)
  │  ├─ Log "Address already in use"
  │  ├─ Call shutdown()
  │  └─ Exit with error
  │
  ├─ Client Connection Error
  │  ├─ Log error
  │  ├─ Continue listening
  │  └─ No server impact
  │
  ├─ Client Decryption Error
  │  ├─ Log "Decryption error"
  │  ├─ Close client connection
  │  └─ Continue serving others
  │
  ├─ Broadcast Error
  │  ├─ Log error for that client
  │  ├─ Mark client for removal
  │  └─ Continue with others
  │
  └─ Socket Timeout
     ├─ Log timeout
     ├─ Close client connection
     └─ Continue serving others
```

---

**All diagrams created for: Encrypted Chat Application v1.0**
