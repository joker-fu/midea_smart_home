"""Port of com.midea.service.encryption.security.{IOTAES, IOTBase64, IOTPWManager}
from Meiju 11.6.20.2 (classes9.dex). D4 verification of key derivation."""

import json

tables = json.load(open('iot_sbox.json'))
SBOX = tables['sbox']
INV_SBOX = tables['inv']
RCON = [1, 2, 4, 8, 16, 32, 64, 128, 27, 54]


def b(v):  # java byte semantics
    v &= 0xFF
    return v - 256 if v > 127 else v


def ub(v):  # unsigned
    return v & 0xFF


class IOTAES:
    def __init__(self, key):
        self.w = [[[0] * 4 for _ in range(4)] for _ in range(11)]
        self._key_expansion(key)

    def _key_expansion(self, key):
        w = self.w
        for i in range(4):
            for j in range(4):
                w[0][i][j] = ub(key[(j * 4) + i])
        for rnd in range(1, 11):
            for col in range(4):
                temp = [0] * 4
                for r in range(4):
                    temp[r] = ub(w[rnd][r][col - 1]) if col != 0 else ub(w[rnd - 1][r][3])
                if col == 0:
                    t0 = temp[0]
                    for i in range(3):
                        temp[i] = SBOX[temp[(i + 1) % 4]]
                    temp[3] = SBOX[t0]
                    temp[0] = ub(temp[0] ^ RCON[rnd - 1])
                for r in range(4):
                    w[rnd][r][col] = ub(w[rnd - 1][r][col] ^ temp[r])

    @staticmethod
    def _ffmul(a, x):
        arr = [b(x)]
        for i in range(1, 4):
            prev = arr[i - 1]
            nxt = b(prev << 1)
            if (prev & 128) != 0:
                nxt = b(nxt ^ 27)
            arr.append(nxt)
        out = 0
        for i in range(4):
            if ((a >> i) & 1) != 0:
                out ^= ub(arr[i])
        return out

    def inv_cipher(self, data):
        out = bytearray(data)
        for off in range(0, len(out), 16):
            self._inv_block(out, off)
        # strip trailing zeros (keep at least 1 byte)
        end = len(out) - 1
        while end > 0 and out[end] == 0:
            end -= 1
        return bytes(out[:end + 1])

    def _inv_block(self, buf, off):
        st = [[0] * 4 for _ in range(4)]
        for i in range(4):
            for j in range(4):
                st[i][j] = buf[(j * 4) + off + i]
        self._add_round_key(st, self.w[10])
        for rnd in range(9, -1, -1):
            # InvShiftRows
            for i in range(1, 4):
                tmp = [st[i][(j - i) % 4] for j in range(4)]
                st[i] = tmp
            # InvSubBytes
            for i in range(4):
                for j in range(4):
                    st[i][j] = INV_SBOX[st[i][j]]
            self._add_round_key(st, self.w[rnd])
            if rnd != 0:
                # InvMixColumns
                for col in range(4):
                    colv = [st[r][col] for r in range(4)]
                    for r in range(4):
                        st[r][col] = (self._ffmul(9, colv[(r + 3) % 4])
                                      ^ self._ffmul(14, colv[r])
                                      ^ self._ffmul(11, colv[(r + 1) % 4])
                                      ^ self._ffmul(13, colv[(r + 2) % 4])) & 0xFF
        for i in range(4):
            for j in range(4):
                buf[(j * 4) + off + i] = st[i][j]

    def _add_round_key(self, st, rk):
        for i in range(4):
            for j in range(4):
                st[j][i] ^= rk[j][i]


DEFAULT_ALPHABET = list(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")


class IOTBase64:
    def __init__(self, alphabet=None):
        self.set_table(alphabet or DEFAULT_ALPHABET)

    def set_table(self, alphabet):
        self.alphabet = alphabet
        self.dec = {}
        for idx, ch in enumerate(alphabet):
            self.dec[ch] = idx

    def decode(self, data):
        out = bytearray()
        quad = []
        for ch in data:
            if ch == '=' or (ch in self.dec):
                quad.append(ch)
                if len(quad) == 4:
                    out += self._decode0(quad)
                    quad = []
        return bytes(out)

    def _decode0(self, q):
        n = 3
        if q[3] == '=':
            n = 2
        if q[2] == '=':
            n = 1
        d = [self.dec.get(c, 0) for c in q]
        res = bytearray()
        res.append(((d[0] << 2) & 0xFC) | ((d[1] >> 4) & 3))
        if n >= 2:
            res.append(((d[1] << 4) & 0xF0) | ((d[2] >> 2) & 0x0F))
        if n >= 3:
            res.append(((d[3] & 0x3F)) | ((d[2] << 6) & 0xC0))
        return bytes(res[:n])


SWITCH_TABLE = [8, 9, 10, 11, 28, 29, 30, 31, 0, 1, 2, 3, 16, 17, 18, 19,
                12, 13, 14, 15, 24, 25, 26, 27, 20, 21, 22, 23, 4, 5, 6, 7]


def pw_transform(buf, inverse):
    n = ((len(buf) + 31) // 32) * 32
    src = bytearray(buf) + bytearray(n - len(buf))
    dst = bytearray(n)
    for i in range(n):
        base = (i // 32) * 32
        k = i % 32
        if inverse:
            # pwUnReplace: dst[i] comes from src[base + switchTable[k]]
            v = src[base + SWITCH_TABLE[k]]
            if k % 2 == 1:
                v = v ^ k          # odd: xor k
            elif k % 4 == 3:
                v = v + k          # k=3,7,11,... (k%4==3): +k
            elif k % 4 == 1:
                pass               # handled above
            else:
                v = v - k if k % 4 == 0 else v + k if False else v
            # adjust: k%4==3 => +k ; k%4==1 odd already xor'd; even k (k%4==2? no even k are 0,2 mod4)
            if k % 2 == 0 and k % 4 == 0:
                v = v - k
            dst[i] = v & 0xFF
        else:
            raise NotImplementedError
    end = len(dst) - 1
    while end >= 0 and dst[end] == 0:
        end -= 1
    return bytes(dst[:end + 1])


def pw_replace_decode(data):
    """pwReplace as used in decode direction (from app: decode calls pwReplace).

    Per index k (0-31): k%2==0 -> unchanged; k%4==1 -> xor k;
    k%4==3 -> +k when k%8==3 else -k, with the k=23 quirk using 29.
    Result lands at dst[base + switchTable[k]].
    """
    n = ((len(data) + 31) // 32) * 32
    src = bytearray(data) + bytearray(n - len(data))
    dst = bytearray(n)
    for i in range(n):
        base = (i // 32) * 32
        k = i % 32
        v = src[i]
        if k % 2 == 1:
            if k % 4 == 1:
                v = v ^ k
            else:
                delta = 29 if k == 23 else k
                v = v + delta if k % 8 == 3 else v - delta
        dst[base + SWITCH_TABLE[k]] = v & 0xFF
    end = len(dst) - 1
    while end >= 0 and dst[end] == 0:
        end -= 1
    return bytes(dst[:end + 1])


ENC_ALPHABET = bytes(json.load(open('enc_alphabet.json')))


def get_alphabet():
    aes = IOTAES(b"rockykaikainihao")
    plain = aes.inv_cipher(ENC_ALPHABET)
    return plain.decode('latin-1')


def iot_decode(s):
    alphabet = get_alphabet()
    b64 = IOTBase64(alphabet)
    raw = b64.decode(s)
    return pw_replace_decode(raw)


if __name__ == '__main__':
    alpha = get_alphabet()
    print('alphabet:', repr(alpha), 'len', len(alpha))
    print('is-permutation-of-64-unique:', len(set(alpha)) == 64)
    for name, raw in [
        ('MAS_KEY (PROD)', 'YMLoZ5tTttyYcKSPdJe13w0Gie5tTYtyzZ1tPe9pjXO='),
        ('IOT_SECRET (PROD)', 'rw04qMdIsdu4jbuiscCKybZJg3T4yJybf3GOUUdFqfq='),
    ]:
        dec = iot_decode(raw)
        print(f'{name}: raw={raw}')
        print(f'    decoded = {dec!r} (hex {dec.hex()})')
