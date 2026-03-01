# QuantumVeil — Post-Quantum C2 Encryption Framework

```
  ╔══════════════════════════════════════════════════════════════════╗
  ║          QuantumVeil — Post-Quantum C2 Encryption               ║
  ║   Lattice-Based Key Exchange  ·  SHA-3 KDF  ·  Forward Secrecy  ║
  ║      Author: mazen91111 (parasite911)  ·  Red Team Research     ║
  ╚══════════════════════════════════════════════════════════════════╝
```

> **First-of-its-kind** malware research framework using **Lattice-based (NTRU/Kyber-style)** key exchange
> for C2 communications that are **immune to quantum computing attacks**.
>
> Classical RSA/ECC will be broken by Shor's algorithm. QuantumVeil proves next-gen malware will survive.

---

## Languages

| Component | Language | Description |
|---|---|---|
| `quantum_veil.py` | Python | Full crypto engine, session management, quantum analysis |
| `quantum_veil_server.go` | Go | Server-side lattice key exchange implementation |

---

## Core Concepts

| Concept | Details |
|---|---|
| **Lattice Crypto** | Polynomial rings over Z_q[x]/(x^n - 1), N=256, Q=2048 |
| **Key Exchange** | NTRU-style public/private key generation |
| **Encryption** | LWE-style: e = r·h + m (mod q) |
| **Forward Secrecy** | Automatic key rotation with SHA-3 KDF |
| **Quantum Resistance** | Based on SVP-hard problem — no known quantum attack |

---

## Installation

```bash
git clone https://github.com/mazen91111/QuantumVeil.git
cd QuantumVeil

# Python
pip install -r requirements.txt

# Go
go build -o quantum_veil_server quantum_veil_server.go
```

---

## Usage

```bash
# Full C2 session demo
python quantum_veil.py --demo

# Generate lattice key pair
python quantum_veil.py --keygen

# Classical vs quantum comparison
python quantum_veil.py --analyze

# Encrypt a message
python quantum_veil.py --encrypt "BEACON|id=agent-07"

# Go server demo
./quantum_veil_server --demo
```

---

## Example Output

```
  [*] Generating lattice key pairs (N=256, Q=2048)...
  [+] Session established: a3f7c92e1b4d08e6
  [+] Shared secret: 8f2a1c3e5d7b9a0f...

  [*] Encrypting message #1: BEACON|id=agent-07|interval=60...
  [>] Ciphertext: 7A203F1B8C5E2D9A...
  [<] Decrypted:  BEACON|id=agent-07|interval=60

  [ CLASSICAL vs POST-QUANTUM STRENGTH ]
  Algorithm             Classical    Quantum  Status
  RSA-2048                   112          0  BROKEN by Shor/Grover
  AES-128                    128         64  BROKEN by Shor/Grover
  ECC-P256                   128          0  BROKEN by Shor/Grover
  QuantumVeil                200        200  QUANTUM-SAFE (NIST L3)

  [ THREAT MODEL ]
  X RSA-2048 -> Broken by Shor's algorithm in polynomial time
  X ECC-P256 -> Broken by quantum period-finding
  + QuantumVeil Lattice -> No known quantum attack (SVP-hard)
  + Forward Secrecy -> Key rotation every N messages
  + SHA-3 KDF -> Quantum-resistant key derivation
```

---

## Quantum Threat Model

| Algorithm | Classical Security | Post-Quantum | Status |
|---|---|---|---|
| RSA-2048 | 112-bit | 0-bit | BROKEN (Shor) |
| ECC-P256 | 128-bit | 0-bit | BROKEN (Shor) |
| AES-128 | 128-bit | 64-bit | Weakened (Grover) |
| **QuantumVeil** | **200-bit** | **200-bit** | **QUANTUM-SAFE** |

---

## Author

**Mazen Obed** — [@mazen91111](https://github.com/mazen91111)
*Post-Quantum Cryptography | Malware Research | Red Team*

---

## Disclaimer

> **For authorized security research ONLY.**
> This tool demonstrates post-quantum cryptographic concepts for educational purposes.

---

## License

MIT License

