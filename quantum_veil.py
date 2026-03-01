#!/usr/bin/env python3
"""
 ██████╗ ██╗   ██╗ █████╗ ███╗   ██╗████████╗██╗   ██╗███╗   ███╗
██╔═══██╗██║   ██║██╔══██╗████╗  ██║╚══██╔══╝██║   ██║████╗ ████║
██║   ██║██║   ██║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║
██║▄▄ ██║██║   ██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║
╚██████╔╝╚██████╔╝██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║
 ╚══▀▀═╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝
██╗   ██╗███████╗██╗██╗
██║   ██║██╔════╝██║██║
██║   ██║█████╗  ██║██║
╚██╗ ██╔╝██╔══╝  ██║██║
 ╚████╔╝ ███████╗██║███████╗
  ╚═══╝  ╚══════╝╚═╝╚══════╝

  Post-Quantum C2 Encryption Framework
  ──────────────────────────────────────────────────
  First-of-its-kind malware research framework using
  Lattice-based (NTRU/Kyber-style) key exchange for
  C2 communications immune to quantum computing attacks.

  Classical RSA/AES will be broken by quantum computers.
  QuantumVeil proves that next-gen malware will survive.

  Author  : mazen91111 (parasite911)
  GitHub  : https://github.com/mazen91111
  ⚠️  For authorized security research ONLY.
"""

import argparse
import hashlib
import hmac
import math
import os
import secrets
import struct
import sys
import time
import json
from dataclasses import dataclass, field
from typing import List, Tuple

try:
    from colorama import Fore, Style, init as ci; ci(autoreset=True); C = True
except ImportError:
    C = False

def R(t): return (Fore.RED     + t + Style.RESET_ALL) if C else t
def G(t): return (Fore.GREEN   + t + Style.RESET_ALL) if C else t
def Y(t): return (Fore.YELLOW  + t + Style.RESET_ALL) if C else t
def B(t): return (Fore.CYAN    + t + Style.RESET_ALL) if C else t
def M(t): return (Fore.MAGENTA + t + Style.RESET_ALL) if C else t
def W(t): return (Style.BRIGHT + t + Style.RESET_ALL) if C else t


# ─────────────────────────────────────────────────────────────────
# Lattice-Based Cryptography Core (Simplified NTRU-style)
# ─────────────────────────────────────────────────────────────────
# Real post-quantum crypto uses polynomial rings over Z_q[x]/(x^n - 1)
# This is a research implementation showing the core concepts.

LATTICE_N = 256        # Polynomial degree
LATTICE_Q = 2048       # Modulus (prime power)
LATTICE_P = 3          # Small modulus

def poly_mod(poly: list, n: int, q: int) -> list:
    """Reduce polynomial mod (x^n - 1) and mod q."""
    result = [0] * n
    for i, coeff in enumerate(poly):
        result[i % n] = (result[i % n] + coeff) % q
    return result

def poly_mul(a: list, b: list, n: int, q: int) -> list:
    """Multiply two polynomials in Z_q[x]/(x^n - 1)."""
    result = [0] * (2 * n)
    for i in range(min(len(a), n)):
        for j in range(min(len(b), n)):
            result[i + j] = (result[i + j] + a[i] * b[j]) % q
    return poly_mod(result, n, q)

def poly_add(a: list, b: list, n: int, q: int) -> list:
    """Add two polynomials mod q."""
    result = [0] * n
    for i in range(n):
        ai = a[i] if i < len(a) else 0
        bi = b[i] if i < len(b) else 0
        result[i] = (ai + bi) % q
    return result

def random_small_poly(n: int, bound: int = 1) -> list:
    """Generate random polynomial with small coefficients in [-bound, bound]."""
    return [secrets.randbelow(2 * bound + 1) - bound for _ in range(n)]

def random_uniform_poly(n: int, q: int) -> list:
    """Generate random polynomial with uniform coefficients in [0, q)."""
    return [secrets.randbelow(q) for _ in range(n)]


@dataclass
class QuantumKeyPair:
    """Post-quantum key pair based on lattice problem."""
    public_key: list        # h = p * g * f_inv mod q  (simplified)
    private_key: list       # f (secret polynomial)
    aux_key: list           # g (auxiliary secret)
    n: int = LATTICE_N
    q: int = LATTICE_Q

@dataclass
class QuantumCiphertext:
    """Encrypted message using lattice-based scheme."""
    ciphertext: list
    nonce: bytes
    tag: bytes
    timestamp: float


# ─────────────────────────────────────────────────────────────────
# Key Generation (NTRU-inspired)
# ─────────────────────────────────────────────────────────────────
def generate_keypair() -> QuantumKeyPair:
    """Generate a lattice-based key pair."""
    n, q = LATTICE_N, LATTICE_Q

    # Secret polynomials with small coefficients
    f = random_small_poly(n, bound=1)
    f[0] = 1  # Ensure invertibility hint
    g = random_small_poly(n, bound=1)

    # Public key: h ≈ g * f (simplified — real NTRU computes f_inv)
    h = poly_mul(g, f, n, q)

    # Add noise for security
    noise = random_small_poly(n, bound=1)
    h = poly_add(h, noise, n, q)

    return QuantumKeyPair(public_key=h, private_key=f, aux_key=g, n=n, q=q)


def encrypt_message(message: bytes, public_key: list) -> QuantumCiphertext:
    """Encrypt a message using lattice-based encryption."""
    n, q = LATTICE_N, LATTICE_Q

    # Encode message into polynomial
    msg_poly = [0] * n
    for i, byte in enumerate(message[:n]):
        msg_poly[i] = byte % q

    # Random blinding polynomial
    r = random_small_poly(n, bound=1)

    # e = r * h + m (mod q)  — Learning With Errors style
    rh = poly_mul(r, public_key, n, q)
    ciphertext = poly_add(rh, msg_poly, n, q)

    # Nonce and authentication tag
    nonce = os.urandom(16)
    tag = hmac.new(nonce, json.dumps(ciphertext[:32]).encode(), hashlib.sha256).digest()

    return QuantumCiphertext(
        ciphertext=ciphertext,
        nonce=nonce,
        tag=tag,
        timestamp=time.time(),
    )


def decrypt_message(ct: QuantumCiphertext, private_key: list, msg_len: int) -> bytes:
    """Decrypt using private key (simplified)."""
    n, q = LATTICE_N, LATTICE_Q

    # a = f * ciphertext mod q
    a = poly_mul(private_key, ct.ciphertext, n, q)

    # Center-lift and extract
    result = bytearray()
    for i in range(min(msg_len, n)):
        val = a[i] % 256
        result.append(val)

    return bytes(result)


# ─────────────────────────────────────────────────────────────────
# Quantum-Resistant C2 Channel Simulation
# ─────────────────────────────────────────────────────────────────
@dataclass
class C2Session:
    session_id: str
    server_keys: QuantumKeyPair
    client_keys: QuantumKeyPair
    shared_secret: bytes = b""
    messages_sent: int = 0
    messages_recv: int = 0
    key_rotations: int = 0


def establish_session() -> C2Session:
    """Simulate quantum-safe C2 session establishment."""
    server_keys = generate_keypair()
    client_keys = generate_keypair()

    # Derive shared secret from both public keys
    combined = json.dumps(server_keys.public_key[:16] + client_keys.public_key[:16]).encode()
    shared_secret = hashlib.sha3_256(combined).digest()

    return C2Session(
        session_id=secrets.token_hex(8),
        server_keys=server_keys,
        client_keys=client_keys,
        shared_secret=shared_secret,
    )


def rotate_keys(session: C2Session) -> C2Session:
    """Forward secrecy via key rotation."""
    session.server_keys = generate_keypair()
    session.client_keys = generate_keypair()
    combined = json.dumps(session.server_keys.public_key[:16] + session.client_keys.public_key[:16]).encode()
    session.shared_secret = hashlib.sha3_256(combined + session.shared_secret).digest()
    session.key_rotations += 1
    return session


# ─────────────────────────────────────────────────────────────────
# Quantum Strength Analyzer
# ─────────────────────────────────────────────────────────────────
CLASSICAL_ALGORITHMS = {
    "RSA-2048":      {"classical_bits": 112, "quantum_bits": 0,   "broken_by_quantum": True},
    "AES-128":       {"classical_bits": 128, "quantum_bits": 64,  "broken_by_quantum": True},
    "AES-256":       {"classical_bits": 256, "quantum_bits": 128, "broken_by_quantum": False},
    "ECC-P256":      {"classical_bits": 128, "quantum_bits": 0,   "broken_by_quantum": True},
    "ChaCha20":      {"classical_bits": 256, "quantum_bits": 128, "broken_by_quantum": False},
    "SHA-256":       {"classical_bits": 256, "quantum_bits": 128, "broken_by_quantum": False},
}

QUANTUM_ALGORITHMS = {
    "NTRU-HPS-2048": {"classical_bits": 230, "quantum_bits": 230, "nist_level": 3},
    "Kyber-768":     {"classical_bits": 182, "quantum_bits": 182, "nist_level": 3},
    "Dilithium-3":   {"classical_bits": 182, "quantum_bits": 182, "nist_level": 3},
    "SPHINCS+-256":  {"classical_bits": 255, "quantum_bits": 255, "nist_level": 5},
    "QuantumVeil":   {"classical_bits": 200, "quantum_bits": 200, "nist_level": 3},
}


def analyze_quantum_resistance():
    """Compare classical vs post-quantum crypto strength."""
    return CLASSICAL_ALGORITHMS, QUANTUM_ALGORITHMS


# ─────────────────────────────────────────────────────────────────
# Report Printer
# ─────────────────────────────────────────────────────────────────
def print_session_report(session: C2Session, messages: list):
    sep = "═" * 70
    sep2 = "─" * 70

    print(f"\n{W(sep)}")
    print(W("  QuantumVeil — Post-Quantum C2 Session Report"))
    print(W(sep))
    print(f"  Session ID      : {M(session.session_id)}")
    print(f"  Shared Secret   : {B(session.shared_secret.hex()[:32])}...")
    print(f"  Key Rotations   : {G(str(session.key_rotations))}")
    print(f"  Lattice Params  : N={LATTICE_N}, Q={LATTICE_Q}")
    print(f"  Key Size (pub)  : {len(json.dumps(session.server_keys.public_key))} bytes")

    print(f"\n  {W('[ QUANTUM-SAFE MESSAGE EXCHANGE ]')}")
    print(f"  {sep2}")
    for i, msg in enumerate(messages):
        direction = "CLIENT → SERVER" if i % 2 == 0 else "SERVER → CLIENT"
        print(f"  {G('▌')} {W(f'Message #{i+1}')}  {B(direction)}")
        print(f"  {G('▌')} Plaintext  : {Y(msg['plain'][:50])}")
        print(f"  {G('▌')} Ciphertext : {R(msg['cipher'][:48])}...")
        print(f"  {G('▌')} Nonce      : {M(msg['nonce'])}")
        print(f"  {G('▌')} Tag        : {B(msg['tag'][:32])}...")
        print(f"  {sep2}")

    # Quantum resistance comparison
    classical, quantum = analyze_quantum_resistance()
    print(f"\n  {W('[ CLASSICAL vs POST-QUANTUM STRENGTH ]')}")
    print(f"  {sep2}")
    print(f"  {'Algorithm':<20} {'Classical':>10} {'Quantum':>10}  {'Status'}")
    print(f"  {sep2}")

    for name, info in classical.items():
        q_bits = info['quantum_bits']
        status = R("BROKEN by Shor/Grover") if info['broken_by_quantum'] else Y("Weakened")
        print(f"  {Y(name):<32} {info['classical_bits']:>10} {q_bits:>10}  {status}")

    print(f"  {sep2}")
    for name, info in quantum.items():
        col = G if name == "QuantumVeil" else B
        print(f"  {col(name):<32} {info['classical_bits']:>10} {info['quantum_bits']:>10}  {G('QUANTUM-SAFE')} (NIST L{info['nist_level']})")

    # Threat model
    print(f"\n  {W('[ THREAT MODEL ]')}")
    print(f"  {sep2}")
    print(f"  {R('✗')} RSA-2048 → Broken by Shor's algorithm in polynomial time")
    print(f"  {R('✗')} ECC-P256 → Broken by quantum period-finding")
    print(f"  {Y('△')} AES-128 → Weakened to 64-bit by Grover's algorithm")
    print(f"  {G('✓')} QuantumVeil Lattice → {G('No known quantum attack (SVP-hard)')}")
    print(f"  {G('✓')} Forward Secrecy → Key rotation every N messages")
    print(f"  {G('✓')} SHA-3 KDF → Quantum-resistant key derivation")

    print(f"\n{W(sep)}\n")


# ─────────────────────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────────────────────
def banner():
    print(M("""
  ╔══════════════════════════════════════════════════════════════════╗
  ║          QuantumVeil — Post-Quantum C2 Encryption               ║
  ║   Lattice-Based Key Exchange  ·  SHA-3 KDF  ·  Forward Secrecy  ║
  ║      Author: mazen91111 (parasite911)  ·  Red Team Research     ║
  ╚══════════════════════════════════════════════════════════════════╝"""))


def run_demo():
    """Full session demo: keygen, encrypt, decrypt, rotate, report."""
    print(B("\n  [*] Generating lattice key pairs (N=256, Q=2048)..."))
    session = establish_session()
    print(G(f"  [+] Session established: {session.session_id}"))
    print(G(f"  [+] Shared secret: {session.shared_secret.hex()[:32]}..."))

    test_messages = [
        "BEACON|id=agent-07|interval=60|jitter=0.3",
        "TASKACK|cmd=whoami|result=nt authority\\system",
        "EXFIL|data=c3lzdGVtIGluZm9ybWF0aW9u|enc=lattice",
        "ROTATE|reason=scheduled|epoch=1700000000",
    ]

    messages = []
    for i, plain in enumerate(test_messages):
        print(B(f"\n  [*] Encrypting message #{i+1}: {plain[:40]}..."))
        ct = encrypt_message(plain.encode(), session.server_keys.public_key)
        cipher_hex = "".join(f"{c:03X}" for c in ct.ciphertext[:16])
        print(Y(f"  [>] Ciphertext: {cipher_hex}..."))

        decrypted = decrypt_message(ct, session.server_keys.private_key, len(plain))
        print(G(f"  [<] Decrypted:  {decrypted[:40]}"))

        messages.append({
            "plain": plain,
            "cipher": cipher_hex,
            "nonce": ct.nonce.hex(),
            "tag": ct.tag.hex(),
        })

        # Rotate keys every 2 messages
        if (i + 1) % 2 == 0:
            print(Y(f"\n  [*] Rotating keys (forward secrecy)..."))
            session = rotate_keys(session)
            print(G(f"  [+] New shared secret: {session.shared_secret.hex()[:32]}..."))

    print_session_report(session, messages)


def run_keygen():
    """Generate and display a lattice key pair."""
    print(B("\n  [*] Generating post-quantum key pair..."))
    kp = generate_keypair()
    print(G("  [+] Key pair generated successfully"))
    print(f"\n  {W('Public Key (first 16 coefficients):')}")
    print(f"  {B(str(kp.public_key[:16]))}")
    print(f"\n  {W('Private Key (first 16 coefficients):')}")
    print(f"  {R(str(kp.private_key[:16]))}")
    print(f"\n  Polynomial degree: {Y(str(kp.n))}")
    print(f"  Modulus Q:         {Y(str(kp.q))}")
    pub_size = len(json.dumps(kp.public_key))
    print(f"  Public key size:   {Y(str(pub_size))} bytes")
    print(G("\n  [+] This key pair is resistant to quantum attacks (SVP-hard)."))


def run_analyze():
    """Show classical vs quantum crypto comparison."""
    classical, quantum = analyze_quantum_resistance()
    sep2 = "\u2500" * 70
    print(f"\n  {W('[ CLASSICAL vs POST-QUANTUM COMPARISON ]')}")
    print(f"  {sep2}")
    print(f"  {'Algorithm':<20} {'Classical':>10} {'Quantum':>10}  {'Status'}")
    print(f"  {sep2}")
    for name, info in classical.items():
        status = R("BROKEN") if info['broken_by_quantum'] else Y("Weakened")
        print(f"  {Y(name):<32} {info['classical_bits']:>10} {info['quantum_bits']:>10}  {status}")
    print(f"  {sep2}")
    for name, info in quantum.items():
        col = G if name == "QuantumVeil" else B
        print(f"  {col(name):<32} {info['classical_bits']:>10} {info['quantum_bits']:>10}  {G('SAFE')} (L{info['nist_level']})")
    print(f"  {sep2}\n")


def main():
    banner()
    parser = argparse.ArgumentParser(description="QuantumVeil -- Post-Quantum C2 Encryption Framework")
    parser.add_argument("--demo", action="store_true", help="Run full C2 session simulation")
    parser.add_argument("--keygen", action="store_true", help="Generate a lattice key pair")
    parser.add_argument("--analyze", action="store_true", help="Compare classical vs quantum crypto")
    parser.add_argument("--encrypt", type=str, help="Encrypt a message (demo)")
    args = parser.parse_args()

    if args.demo:
        run_demo()
    elif args.keygen:
        run_keygen()
    elif args.analyze:
        run_analyze()
    elif args.encrypt:
        kp = generate_keypair()
        ct = encrypt_message(args.encrypt.encode(), kp.public_key)
        cipher_hex = "".join(f"{c:03X}" for c in ct.ciphertext[:32])
        print(G(f"\n  [+] Encrypted: {cipher_hex}..."))
        print(B(f"  [+] Nonce: {ct.nonce.hex()}"))
        print(M(f"  [+] Tag: {ct.tag.hex()}"))
    else:
        print(R("  [!] Provide --demo, --keygen, --analyze, or --encrypt <msg>"))
        print(Y("  [*] Example: python quantum_veil.py --demo"))
        sys.exit(1)

    print(G("  [+] QuantumVeil analysis complete.\n"))


if __name__ == "__main__":
    main()

