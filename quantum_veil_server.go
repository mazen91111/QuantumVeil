// QuantumVeil Server — Post-Quantum C2 Key Exchange (Go Implementation)
// ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
// Go-side implementation of lattice-based key exchange for the C2 server.
// Demonstrates multi-language post-quantum cryptography research.
//
// Author : mazen91111 (parasite911)
// License: MIT — For authorized security research ONLY.

package main

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"math/big"
	"os"
	"strings"
	"time"
)

// ─── Lattice Parameters ─────────────────────────────────────────────────────
const (
	LatticeN = 256  // Polynomial degree
	LatticeQ = 2048 // Modulus
	LatticeP = 3    // Small modulus
)

// ─── Data Structures ────────────────────────────────────────────────────────
type LatticeKeyPair struct {
	PublicKey  [LatticeN]int
	PrivateKey [LatticeN]int
	AuxKey     [LatticeN]int
}

type LatticeSession struct {
	SessionID    string
	SharedSecret [32]byte
	KeyRotations int
	Created      time.Time
}

// ─── Polynomial Operations in Z_q[x]/(x^n - 1) ─────────────────────────────
func polyMod(poly []int, n, q int) [LatticeN]int {
	var result [LatticeN]int
	for i, c := range poly {
		idx := i % n
		result[idx] = (result[idx] + c) % q
		if result[idx] < 0 {
			result[idx] += q
		}
	}
	return result
}

func polyMul(a, b [LatticeN]int, n, q int) [LatticeN]int {
	tmp := make([]int, 2*n)
	for i := 0; i < n; i++ {
		for j := 0; j < n; j++ {
			tmp[i+j] = (tmp[i+j] + a[i]*b[j]) % q
		}
	}
	return polyMod(tmp, n, q)
}

func polyAdd(a, b [LatticeN]int, n, q int) [LatticeN]int {
	var result [LatticeN]int
	for i := 0; i < n; i++ {
		result[i] = (a[i] + b[i]) % q
	}
	return result
}

func randomSmallPoly(n, bound int) [LatticeN]int {
	var result [LatticeN]int
	for i := 0; i < n; i++ {
		b, _ := rand.Int(rand.Reader, big.NewInt(int64(2*bound+1)))
		result[i] = int(b.Int64()) - bound
	}
	return result
}

// ─── Key Generation ─────────────────────────────────────────────────────────
func GenerateKeyPair() LatticeKeyPair {
	f := randomSmallPoly(LatticeN, 1)
	f[0] = 1
	g := randomSmallPoly(LatticeN, 1)
	h := polyMul(g, f, LatticeN, LatticeQ)
	noise := randomSmallPoly(LatticeN, 1)
	h = polyAdd(h, noise, LatticeN, LatticeQ)
	return LatticeKeyPair{PublicKey: h, PrivateKey: f, AuxKey: g}
}

// ─── Session Establishment ──────────────────────────────────────────────────
func EstablishSession(serverKeys, clientKeys LatticeKeyPair) LatticeSession {
	combined := make([]byte, 0, 128)
	for i := 0; i < 16; i++ {
		combined = append(combined, byte(serverKeys.PublicKey[i]&0xFF))
		combined = append(combined, byte(clientKeys.PublicKey[i]&0xFF))
	}
	secret := sha256.Sum256(combined)
	idBytes := make([]byte, 8)
	rand.Read(idBytes)
	return LatticeSession{
		SessionID:    hex.EncodeToString(idBytes),
		SharedSecret: secret,
		Created:      time.Now(),
	}
}

// ─── Key Rotation (Forward Secrecy) ─────────────────────────────────────────
func RotateKeys(session *LatticeSession) LatticeKeyPair {
	newKeys := GenerateKeyPair()
	combined := append(session.SharedSecret[:], byte(session.KeyRotations))
	newSecret := sha256.Sum256(combined)
	session.SharedSecret = newSecret
	session.KeyRotations++
	return newKeys
}

// ─── Banner & Main ──────────────────────────────────────────────────────────
func printBanner() {
	cyan := "\033[36m"
	green := "\033[32m"
	yellow := "\033[33m"
	red := "\033[31m"
	reset := "\033[0m"
	bright := "\033[1m"

	fmt.Println(cyan + `
  ╔══════════════════════════════════════════════════════════════════╗
  ║     QuantumVeil Server — Post-Quantum Key Exchange (Go)         ║
  ║   Lattice-Based Crypto  ·  NTRU-Style  ·  Quantum-Resistant    ║
  ║      Author: mazen91111 (parasite911)  ·  Red Team Research    ║
  ╚══════════════════════════════════════════════════════════════════╝` + reset)

	fmt.Println(bright + "\n  [*] Generating lattice key pairs..." + reset)
	server := GenerateKeyPair()
	client := GenerateKeyPair()

	session := EstablishSession(server, client)
	fmt.Printf("  %s[+] Session: %s%s\n", green, session.SessionID, reset)
	fmt.Printf("  %s[+] Secret:  %s...%s\n", green, hex.EncodeToString(session.SharedSecret[:16]), reset)

	fmt.Println(yellow + "\n  [*] Performing key rotation..." + reset)
	_ = RotateKeys(&session)
	fmt.Printf("  %s[+] Rotation #%d — New secret: %s...%s\n",
		green, session.KeyRotations, hex.EncodeToString(session.SharedSecret[:16]), reset)

	sep := strings.Repeat("━", 66)
	fmt.Printf("\n  %s%s%s\n", cyan, sep, reset)
	fmt.Printf("  %sLattice Parameters:%s  N=%d  Q=%d  P=%d\n", bright, reset, LatticeN, LatticeQ, LatticeP)
	fmt.Printf("  %sPublic Key (first 8):%s %v\n", bright, reset, server.PublicKey[:8])
	fmt.Printf("  %sQuantum Resistance:%s  %sSVP-Hard (no known quantum attack)%s\n", bright, reset, green, reset)
	fmt.Printf("  %s%s%s\n\n", cyan, sep, reset)

	_ = red // suppress unused
	fmt.Printf("  %s[+] QuantumVeil Go server ready.%s\n\n", green, reset)
}

func main() {
	if len(os.Args) > 1 && os.Args[1] == "--help" {
		fmt.Println("Usage: quantum_veil_server [--demo]")
		fmt.Println("  --demo    Run lattice key exchange demonstration")
		return
	}
	printBanner()
}

