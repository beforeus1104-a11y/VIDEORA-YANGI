#!/usr/bin/env python3
"""Put a new Videora web build (index.html) into the existing Android shell APK.

The Android wrapper (package uz.videora.app) only loads assets/index.html in a
WebView, so a new app version = the same shell with a new index.html.
This script writes an UNSIGNED, UNALIGNED apk; run zipalign + apksigner after.

usage: repack.py BASE.apk index.html VERSION OUT.apk
  VERSION like 8.9.9  -> versionName "8.9.9", versionCode 80909
"""
import struct, sys, zipfile

base, html, ver, out = sys.argv[1:5]
maj, mi, pa = (int(x) for x in ver.split('.'))
code = maj * 10000 + mi * 100 + pa

page = open(html, 'rb').read()
if ("(function(){var B='%s';" % ver).encode() not in page[:400]:
    sys.exit('index.html is not version %s' % ver)

def patch_manifest(m):
    # versionCode: Res_value(size=8, res0=0, type=INT_DEC 0x10, data=old)
    if m.count(b'\x08\x00\x00\x10' + struct.pack('<I', 360)) != 1:
        sys.exit('versionCode 360 not found in AndroidManifest.xml (base apk changed?)')
    m = m.replace(b'\x08\x00\x00\x10' + struct.pack('<I', 360),
                  b'\x08\x00\x00\x10' + struct.pack('<I', code))
    # versionName lives in the UTF-16 string pool; keep the same length (5 chars)
    old, new = '6.6.0'.encode('utf-16-le'), ver.encode('utf-16-le')
    if len(old) != len(new) or m.count(old) != 1:
        sys.exit('cannot patch versionName to %s' % ver)
    return m.replace(old, new)

zin = zipfile.ZipFile(base)
with zipfile.ZipFile(out, 'w') as zout:
    for i in zin.infolist():
        n = i.filename
        if n.startswith('META-INF/') and n.split('/')[-1].upper().endswith(('.SF', '.RSA', '.EC', '.DSA', '.MF')):
            continue  # old signature
        data = zin.read(i)
        if n == 'assets/index.html':
            data = page
        elif n == 'AndroidManifest.xml':
            data = patch_manifest(data)
        zi = zipfile.ZipInfo(n, date_time=i.date_time)
        zi.compress_type = i.compress_type  # resources.arsc and media stay STORED
        zi.external_attr = i.external_attr
        zout.writestr(zi, data, compresslevel=9 if i.compress_type == zipfile.ZIP_DEFLATED else None)
print('ok', out, 'versionName', ver, 'versionCode', code)
