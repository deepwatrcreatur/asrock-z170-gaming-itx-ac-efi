"""Build EFI/OC/config.plist for amethyst from OpenCore's Sample.plist.

Usage: python3 -I src/build_config.py <Sample.plist> <out config.plist>
PlatformInfo is left as placeholders; fill it locally (never commit serials).
"""
import plistlib, sys

sample, out = sys.argv[1], sys.argv[2]
c = plistlib.load(open(sample, "rb"))

def drop_comments(d):
    for k in [k for k in d if k.startswith("#")]:
        del d[k]

# ACPI
c["ACPI"]["Add"] = [
    {"Comment": n, "Enabled": True, "Path": n}
    for n in ("SSDT-PLUG.aml", "SSDT-EC-USBX.aml")
]
c["ACPI"]["Delete"] = []
c["ACPI"]["Patch"] = []
q = c["ACPI"]["Quirks"]
q.update(FadtEnableReset=False, NormalizeHeaders=False, RebaseRegions=False,
         ResetHwSig=False, ResetLogoStatus=True, SyncTableIds=False)

# Booter: Skylake desktop (Dortania)
c["Booter"]["MmioWhitelist"] = []
c["Booter"]["Patch"] = []
c["Booter"]["Quirks"].update(
    AvoidRuntimeDefrag=True, DevirtualiseMmio=False, EnableSafeModeSlide=True,
    EnableWriteUnprotector=True, ProvideCustomSlide=True,
    RebuildAppleMemoryMap=False, SetupVirtualMap=True,
    SyncRuntimePermissions=False, ResizeAppleGpuBars=-1)

# DeviceProperties: ALC1150 on the Z170 HDA controller
c["DeviceProperties"]["Add"] = {
    "PciRoot(0x0)/Pci(0x1f,0x3)": {"layout-id": (1).to_bytes(4, "little")},
}
c["DeviceProperties"]["Delete"] = {}

# Kernel
def kext(bundle, exe=None):
    name = bundle[:-5]
    return {"Arch": "Any", "BundlePath": bundle, "Comment": name, "Enabled": True,
            "ExecutablePath": f"Contents/MacOS/{exe or name}", "MaxKernel": "",
            "MinKernel": "", "PlistPath": "Contents/Info.plist"}
# INVARIANT: Lilu first, VirtualSMC before its plugins.
c["Kernel"]["Add"] = [kext(k) for k in (
    "Lilu.kext", "VirtualSMC.kext", "SMCProcessor.kext", "SMCSuperIO.kext",
    "WhateverGreen.kext", "AppleALC.kext", "IntelMausi.kext", "NVMeFix.kext",
    "RestrictEvents.kext")]
# WHY: without Bluetooth hardware, IOBluetoothFamily attaches a ghost UART
# controller on MacPro7,1, causing BlueTool/bluetoothd to crash-loop every 31s
# and leak Mach ports into WirelessRadioManagerd and audioaccessoryd.
c["Kernel"]["Block"] = [{
    "Arch": "Any",
    "Comment": "Disable Bluetooth stack on Bluetooth-less hackintosh",
    "Enabled": True,
    "Identifier": "com.apple.iokit.IOBluetoothFamily",
    "MaxKernel": "",
    "MinKernel": "",
    "Strategy": "Exclude",
}]
c["Kernel"]["Patch"] = []
c["Kernel"]["Force"] = []
c["Kernel"]["Quirks"].update(
    AppleCpuPmCfgLock=True, AppleXcpmCfgLock=True, DisableIoMapper=True,
    DisableLinkeditJettison=True, PanicNoKextDump=True,
    PowerTimeoutKernelPanic=True, XhciPortLimit=False, CustomSMBIOSGuid=False)

# Misc
b = c["Misc"]["Boot"]
# WHY: the installer (com.apple.recovery.boot) is an auxiliary entry;
# hiding it left only the stick's own BOOTx64.efi, which re-entered OpenCore.
b.update(HideAuxiliary=False, PickerMode="Builtin", ShowPicker=True, Timeout=5)
c["Misc"]["Debug"].update(AppleDebug=True, ApplePanic=True, DisableWatchDog=True, Target=67)
c["Misc"]["Security"].update(AllowSetDefault=True, BlacklistAppleUpdate=True,
    ScanPolicy=0, SecureBootModel="Disabled", Vault="Optional",
    ExposeSensitiveData=6, DmgLoading="Signed")
c["Misc"]["Entries"] = []
c["Misc"]["Tools"] = [{
    "Arguments": "", "Auxiliary": True, "Comment": "OpenShell", "Enabled": True,
    "Flavour": "OpenShell:UEFIShell:Shell", "FullNvramAccess": False,
    "Name": "UEFI Shell", "Path": "OpenShell.efi", "RealPath": False,
    "TextMode": False}]

# NVRAM
g = "7C436110-AB2A-4BBB-A880-FE41995C9F82"
add = c["NVRAM"]["Add"]
add[g] = {
    "boot-args": "-v keepsyms=1 debug=0x100",
    "csr-active-config": bytes(4),
    "prev-lang:kbd": b"en-US:0",
    "run-efi-updater": "No",
}
c["NVRAM"]["Delete"][g] = sorted(add[g].keys())
c["NVRAM"]["WriteFlash"] = True

# PlatformInfo: MacPro7,1, placeholders only
gen = c["PlatformInfo"]["Generic"]
gen.update(SystemProductName="MacPro7,1", SystemSerialNumber="FILL_ME",
           MLB="FILL_ME", SystemUUID="00000000-0000-0000-0000-000000000000",
           ROM=bytes(6))
c["PlatformInfo"]["Automatic"] = True
c["PlatformInfo"]["UpdateSMBIOSMode"] = "Create"

# UEFI
c["UEFI"]["Drivers"] = [
    {"Arguments": "", "Comment": d, "Enabled": True, "HideVerbose": False, "LoadEarly": False, "Path": d}
    for d in ("HfsPlus.efi", "OpenRuntime.efi", "ResetNvramEntry.efi")]
c["UEFI"]["ConnectDrivers"] = True
c["UEFI"]["Quirks"].update(RequestBootVarRouting=True, ReleaseUsbOwnership=False,
                           ResizeGpuBars=-1)
c["UEFI"]["Output"]["ProvideConsoleGop"] = True

plistlib.dump(c, open(out, "wb"), sort_keys=False)
