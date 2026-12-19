"""Copy the sanitized config.plist and fill PlatformInfo for one machine.

Usage: python3 -I src/fill_platforminfo.py EFI/OC/config.plist OUT.plist \
           SERIAL MLB UUID ROM_MAC
Write OUT.plist onto the USB stick or ESP only; never commit it.
"""
import plistlib, sys

src, out, serial, mlb, uuid, rom = sys.argv[1:7]
c = plistlib.load(open(src, "rb"))
g = c["PlatformInfo"]["Generic"]
g.update(SystemSerialNumber=serial, MLB=mlb, SystemUUID=uuid,
         ROM=bytes.fromhex(rom.replace(":", "")))
plistlib.dump(c, open(out, "wb"), sort_keys=False)
