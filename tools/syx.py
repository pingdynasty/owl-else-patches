"""tools/syx.py patch.bin out.syx: an OWL patch binary as a sysex upload file, framed as OwlProgram's FirmwareSender
frames it (250-byte messages of 210 bytes of the binary each), for OpenWareLab's web uploader or any sysex sender.

Messages: a header (index 0, the binary's length), the data (index 1, 2, ...), and a last one with the binary's CRC32.
"""
import sys, zlib

HEADER = [0xF0, 0x7D, 0x52, 0x10]  # OpenWare sysex: manufacturer, omni device, SYSEX_FIRMWARE_UPLOAD
CHUNK = 210  # bytes of the binary a message


def to_sysex(data):
    """7 bytes as 8 sysex bytes: their high bits first, then their low 7 bits"""
    out = []
    for i in range(0, len(data), 7):
        c = data[i:i + 7]
        out.append(sum((b >> 7) << j for j, b in enumerate(c)))
        out.extend(b & 0x7F for b in c)
    return out


def enc_int(v):
    return to_sysex(v.to_bytes(4, "big"))


def syx(data):
    msgs = [HEADER + enc_int(0) + enc_int(len(data)) + [0xF7]]
    for i, off in enumerate(range(0, len(data), CHUNK)):
        msgs.append(HEADER + enc_int(i + 1) + to_sysex(data[off:off + CHUNK]) + [0xF7])
    msgs.append(HEADER + enc_int(len(msgs)) + enc_int(zlib.crc32(data)) + [0xF7])
    return bytes(b for m in msgs for b in m)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    open(sys.argv[2], "wb").write(syx(open(sys.argv[1], "rb").read()))
