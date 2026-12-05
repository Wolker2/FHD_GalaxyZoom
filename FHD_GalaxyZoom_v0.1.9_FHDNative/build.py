#!/usr/bin/env python3
"""Build script for Space Rangers HD (SRHD / КР2HD) FHD mod.
Compiles readable BlockPar CFG/*.txt files into game-ready .dat archives
(ZL01 + CRC32 + Delphi Park-Miller PRNG) and packages the mod into dist/.
"""
import os, re, struct, zlib, shutil

KEY_BLOCKPAR = 0xB1E8C689
KEY_CACHEDATA = 0xEA8F3F37

def prng_xor(data: bytes, seed: int, key: int) -> bytes:
    out = bytearray(data)
    k = (seed ^ key) & 0xFFFFFFFF
    if k >= 0x80000000: k -= 0x100000000
    for i in range(len(out)):
        hi = int(k / 127773); lo = k - hi * 127773
        k = 16807 * lo - 2836 * hi
        if k <= 0: k += 0x7FFFFFFF
        out[i] ^= (k - 1) & 0xFF
    return bytes(out)

def parse_txt(text: str):
    lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    root = [1, []]
    stack = [root]
    i = 0
    n = len(lines)
    while i < n:
        raw = lines[i]
        s = raw.strip()
        i += 1
        if not s:
            continue
        if s == '}':
            stack.pop()
            continue
        m_blk = re.match(r'^(.+?)\s+([\^~])\{$', s)
        if m_blk:
            name, kind = m_blk.group(1), m_blk.group(2)
            sub = [1 if kind == '^' else 0, []]
            stack[-1][1].append([0, 0, 2, name, sub])
            stack.append(sub)
            continue
        if '=' in s:
            k, v = s.split('=', 1)
            if v == '<<<':
                buf = []
                while i < n and lines[i].strip() != '>>>':
                    buf.append(lines[i])
                    i += 1
                i += 1
                v = '\r\n'.join(buf)
            stack[-1][1].append([0, 0, 1, k, v])
    return root

def fix_sorted(blk):
    srt, items = blk
    for it in items:
        if it[2] == 2: fix_sorted(it[4])
    if srt == 1:
        items.sort(key=lambda x: x[3])
        n = len(items); i = 0
        while i < n:
            j = i + 1
            while j < n and items[j][3] == items[i][3]: j += 1
            for k in range(j - i):
                items[i + k][0] = k
                items[i + k][1] = (j - i) if k == 0 else 0
            i = j

def serialize_blockpar(blk, out=None):
    if out is None: out = bytearray()
    srt, items = blk
    out.append(srt)
    out.extend(struct.pack('<I', len(items)))
    for idx, unk, typ, name, val in items:
        if srt == 1: out.extend(struct.pack('<II', idx, unk))
        out.append(typ)
        out.extend(name.encode('utf-16le') + b'\x00\x00')
        if typ == 1: out.extend(val.encode('utf-16le') + b'\x00\x00')
        else: serialize_blockpar(val, out)
    return out

def serialize_cachedata(blk, out=None):
    if out is None: out = bytearray()
    _, items = blk
    out.extend(struct.pack('<I', len(items)))
    for _, _, typ, name, val in items:
        out.append(typ)
        out.extend(name.encode('utf-16le') + b'\x00\x00')
        if typ == 1: out.extend(val.encode('utf-16le') + b'\x00\x00')
        else: serialize_cachedata(val, out)
    return out

def compile_dat(txt_path: str, dat_path: str, is_cache: bool = False):
    key = KEY_CACHEDATA if is_cache else KEY_BLOCKPAR
    blk = parse_txt(open(txt_path, 'r', encoding='utf-8').read())
    if is_cache:
        body = bytes(serialize_cachedata(blk))
    else:
        fix_sorted(blk)
        body = bytes(serialize_blockpar(blk))
    zl = b'ZL01' + struct.pack('<I', len(body)) + zlib.compress(body, 9)
    crc = zlib.crc32(zl) & 0xFFFFFFFF
    seed = 0x12345678
    os.makedirs(os.path.dirname(dat_path), exist_ok=True)
    open(dat_path, 'wb').write(struct.pack('<II', crc, seed) + prng_xor(zl, seed, key))
    print(f"Compiled {txt_path} -> {dat_path} ({len(body)} B raw, CRC32={crc:#010x})")

def main():
    mod_name = os.path.basename(os.path.abspath('.'))
    dist_mod = os.path.join('dist', 'Mods', 'FHD_MODS', mod_name)
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    os.makedirs(dist_mod, exist_ok=True)
    if os.path.exists('ModuleInfo.txt'):
        shutil.copy2('ModuleInfo.txt', os.path.join(dist_mod, 'ModuleInfo.txt'))
    for rel, is_cache in [
        ('CFG/Main.txt', False),
        ('CFG/Rus/Lang.txt', False),
        ('CFG/Eng/Lang.txt', False),
        ('CFG/CacheData.txt', True),
    ]:
        if os.path.exists(rel):
            compile_dat(rel, os.path.join(dist_mod, rel[:-4] + '.dat'), is_cache=is_cache)
    print("Build complete:", dist_mod)

if __name__ == '__main__':
    main()
