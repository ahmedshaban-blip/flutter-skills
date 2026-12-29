"""Catalogue entries: cryptography."""

from fields import build

# title, control, MASWE, Top 10, profile, group, default severity, impact, fix
_RAW = {
    "CR-01": (
        "Weak cipher mode, fixed IV, or a hardcoded key", "MASVS-CRYPTO-1", "MASWE-0007",
        "M10", "MAS-L1", "crypto", "High",
        "The ciphertext can be read or rewritten without the key.",
        "Use an authenticated mode with a random IV per message, and a key that is not in the code.",
    ),
    "CR-02": (
        "Fast hash used on a password", "MASVS-CRYPTO-1", "MASWE-0008", "M10", "MAS-L1",
        "crypto", "High",
        "The stored password falls to a word list in seconds.",
        "Use a password hash built for it, such as bcrypt, scrypt or Argon2, and prefer doing it on the server.",
    ),
    "CR-03": (
        "Non-cryptographic random used for a security value", "MASVS-CRYPTO-1", "MASWE-0012",
        "M10", "MAS-L1", "crypto", "High",
        "A token, nonce or reset code built from Random() is predictable.",
        "Use Random.secure() for anything an attacker must not guess.",
    ),
    "CR-04": (
        "Key material stored outside the platform keystore", "MASVS-CRYPTO-2", "MASWE-0016",
        "M10", "MAS-L2", "crypto", "High",
        "Anyone who reads the app's files reads the key that protects them.",
        "Generate the key in the keystore and keep only a handle in the app.",
    ),
    "CR-05": (
        "No key rotation, or a key that survives a new biometric enrollment", "MASVS-CRYPTO-2",
        "MASWE-0015", "M10", "MAS-L2", "crypto", "Medium",
        "A stolen key stays valid, and a new fingerprint opens old data.",
        "Invalidate keys on enrollment change, and plan a rotation path.",
    ),
}

CHECKS = build(_RAW)
