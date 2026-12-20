"""Minimal helpers for DBXV1 files: CRILAYLA decompression and EMM (material) parsing."""
import struct


def crilayla_decompress(data: bytes) -> bytes:
    if data[:8] != b"CRILAYLA":
        return data
    usize, hsize = struct.unpack_from("<II", data, 8)
    comp_end = 16 + hsize
    header = data[comp_end:comp_end + 0x100]
    out = bytearray(usize + 0x100)
    out[0:0x100] = header
    pos = [comp_end - 1]
    state = {"bit": 0, "cur": 0}

    def bits(n):
        v = 0
        for _ in range(n):
            if state["bit"] == 0:
                state["cur"] = data[pos[0]]
                pos[0] -= 1
                state["bit"] = 8
            state["bit"] -= 1
            v = (v << 1) | ((state["cur"] >> state["bit"]) & 1)
        return v

    o = usize - 1
    while o >= 0:
        if bits(1):
            off = bits(13) + 3
            ln = 3
            for step in (2, 3, 5, 8):
                v = bits(step)
                ln += v
                if v != (1 << step) - 1:
                    break
            else:
                while True:
                    v = bits(8)
                    ln += v
                    if v != 255:
                        break
            for _ in range(ln):
                out[o + 0x100] = out[o + 0x100 + off]
                o -= 1
        else:
            out[o + 0x100] = bits(8)
            o -= 1
    return bytes(out)


def _cstr(b: bytes) -> str:
    return b.split(b"\0", 1)[0].decode("ascii", "replace")


def parse_emm(buf: bytes):
    """Return list of materials: {name, shader, params:[(name, type, value, value_offset)]}."""
    assert buf[:4] == b"#EMM"
    count = struct.unpack_from("<I", buf, 0x10)[0]
    offs = struct.unpack_from("<%dI" % count, buf, 0x14)
    mats = []
    for off in offs:
        base = 0x10 + off
        name = _cstr(buf[base:base + 32])
        shader = _cstr(buf[base + 32:base + 64])
        n = struct.unpack_from("<I", buf, base + 64)[0]
        params = []
        p = base + 68
        for _ in range(n):
            pname = _cstr(buf[p:p + 32])
            ptype = struct.unpack_from("<I", buf, p + 32)[0]
            raw = buf[p + 36:p + 40]
            val = struct.unpack("<f", raw)[0] if ptype != 65537 else struct.unpack("<I", raw)[0]
            params.append((pname, ptype, val, p + 36))
            p += 40
        mats.append({"name": name, "shader": shader, "params": params})
    return mats


def emb_files(buf: bytes):
    """Yield (offset, size) of each embedded file in an #EMB archive (file table layout)."""
    assert buf[:4] == b"#EMB"
    count = struct.unpack_from("<I", buf, 0x0C)[0]
    tbl = struct.unpack_from("<I", buf, 0x18)[0]
    out = []
    for i in range(count):
        off, size = struct.unpack_from("<II", buf, tbl + i * 8)
        out.append((off, size))
    return out
