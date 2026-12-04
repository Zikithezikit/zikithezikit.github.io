pykyber 3.0.0, draft-connolly-cfrg-xwing-kem-11, 3 test vectors in the draft
vector 1: seed 7f9c2ba4e88f827d..., pykyber gives the draft's public key and shared secret d2df0522128f09dd...; so do the separate pieces
vector 2: seed badfd6dfaac359a5..., pykyber gives the draft's public key and shared secret f2e86241c64d60f6...; so do the separate pieces
vector 3: seed ef58538b8d23f877..., pykyber gives the draft's public key and shared secret 953f7f4e8c5b5049...; so do the separate pieces

vector 1: ss_M 7631eaf24bcc7ba2..., ss_X 1e53cb26910141b4..., ss d2df0522128f09dd...
last byte 15 -> 95: ss_M same, ss_X same, X-Wing secret 7fa67766e662f62b... (was d2df0522128f09dd...)
first byte b8 -> b9: ss_M 25cf71219f8b5adb... (was 7631eaf24bcc7ba2...), ss_X same, X-Wing secret 0a403cbc6fe416a9...

| Class | Key generation | Encapsulation | Decapsulation |
|---|---:|---:|---:|
| `ML_KEM_768` | 56 µs | 59 µs | 73 µs |
| `ML_KEM_768_X25519` | 101 µs | 154 µs | 217 µs |

SHA3-256 with hashlib: 134 bytes 783 ns, 1,222 bytes 3341 ns, ratio 4.27, difference 2.56 µs
