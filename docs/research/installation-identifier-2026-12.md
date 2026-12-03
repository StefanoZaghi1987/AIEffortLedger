# Installation identifiers across operating systems — research of December 2026

Point-in-time research that examines the installation identifiers read on Windows, Linux, and macOS and their
behaviour when a virtual machine or disk image is cloned. Facts are the state on 2026-12-03 and reflect vendor and
project documentation as published on that date; the specifications (`docs/spec/architecture.md` and
`docs/spec/ingestion.md`) and `src/ai_effort_ledger/platform/identity.py` are the current truth of the product, and
this file is not updated.

Two sentences of the specifications concern these facts. First, `docs/spec/architecture.md` states: "The installation
identifier is `MachineGuid` of the Windows registry, `/etc/machine-id` on Linux, and `IOPlatformUUID` of `ioreg` on
macOS." Second, `docs/spec/ingestion.md` at the start of review 4 stated: "A clone of a virtual machine keeps the
installation identifier" (narrowed to "can keep" in review 4 on the findings below). In
`src/ai_effort_ledger/platform/identity.py`, the core reads `MachineGuid` under
`HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Cryptography` on Windows, `/etc/machine-id` on Linux, and the `"IOPlatformUUID"`
property from `ioreg -rd1 -c IOPlatformExpertDevice` on macOS.

Only primary sources are cited: documentation or upstream source files of the vendor or project that defines each
identifier, and documentation of virtual-machine vendors for cloning behaviour. Blogs, Q&A threads, and forums are
excluded. Any fact that no primary source establishes is written explicitly as not established.

## Windows — `MachineGuid`

- Registry key and what it identifies: **not established by a primary source.** A search across all official Microsoft
  Learn documentation for `MachineGuid` (`category eq 'Documentation'`) returns nine pages in total: five `[MS-COM]`
  protocol pages describing an abstract COM security-envoy variable, `Legacy System Restore Reference` describing a
  Windows XP SP2 text file (`MachineGUID.txt`), one HPC Cluster Manager XML reference for an SMBIOS node GUID, and two
  large Windows 11 required diagnostic-data field inventories (truncated past 100,000 characters; see below). No
  official documentation page on `learn.microsoft.com` or `support.microsoft.com` defines the registry value
  `MachineGuid` under `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Cryptography` or states what it identifies.
- When the system creates `MachineGuid`: **not established by a primary source.** No official Microsoft documentation
  page states when Windows generates `MachineGuid` or which Windows component writes it.
- Stability across boots: **not established for `MachineGuid` itself by a primary source.** Microsoft does not document
  whether `MachineGuid` stays constant across boots, feature updates, or hardware changes.
- Underlying registry hive persistence: `HKEY_LOCAL_MACHINE\Software` is a standard persistent hive whose supporting
  files (`Software`, `Software.log`, `Software.sav`) reside on disk in `%SystemRoot%\System32\Config` and are "loaded
  into memory when the operating system is started"
  ([Registry Hives](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-hives)). This establishes on-disk
  persistence for values stored in the `Software` hive in general, not a vendor guarantee for `MachineGuid`.
- Behaviour on a clone of a virtual machine or disk image: **not established for `MachineGuid` by name by a primary
  source.** Because `HKEY_LOCAL_MACHINE\Software` is stored on disk in `%SystemRoot%\System32\Config\Software`, a raw
  disk or virtual-machine copy duplicates the hive unless generalization resets it, but no Microsoft primary source
  names `MachineGuid` as either preserved by a clone or reset by `Sysprep /generalize`.
- Vendor prescription for cloning and imaging: Microsoft requires generalization with `Sysprep /generalize` before
  capturing or copying any Windows installation for another machine. "Moving or copying a Windows image to a different
  computer without running the `Sysprep /generalize` command is not supported. You must use the `Sysprep /generalize`
  command to generalize a complete Windows installation before you can use the installation for deployment to a new
  computer, whether you use imaging, hard disk duplication, or another method"
  ([Sysprep Command-Line Options][src-1],
  [Sysprep Overview][src-2],
  [generalize](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/generalize)).
- What `Sysprep /generalize` removes: "Sysprep removes all unique system information from the Windows installation.
  Sysprep resets the security ID (SID), clears any system restore points, and deletes event logs"
  ([Sysprep Command-Line Options][src-1],
  [Sysprep (Generalize)][src-3]).
  Microsoft's disk-duplication policy (KB 314828) adds that "In addition to the computer SID, many other components and
  features must be cleaned up, generalized, or specialized in order to be imaged" (explicitly noting "This is not a
  comprehensive list"), and that Microsoft does not support running Sysprep after an ungeneralized image has already
  been deployed
  ([disk duplication policy][src-4]).
- Virtual-machine generalization: `Sysprep /generalize /oobe /mode:vm` "Generalizes a Virtual Hard Disk (VHD) so that
  you can deploy the VHD as a VHD on the same Virtual Machine (VM) or hypervisor"
  ([Sysprep Command-Line Options][src-1]).
  In Azure Virtual Machines, Microsoft distinguishes generalized images (created after `sysprep.exe /generalize
  /shutdown`) from *specialized* images in an Azure Compute Gallery, which "retain machine specific information"
  ([Azure VM generalize](https://learn.microsoft.com/en-us/azure/virtual-machines/generalize)).

## Linux — `/etc/machine-id`

- Path and format: `/etc/machine-id` "contains the unique machine ID of the local system that is set during
  installation or boot." It holds "a single newline-terminated, hexadecimal, 32-character, lowercase ID" corresponding
  to a 16-byte/128-bit value; "This ID may not be all zeros", and it "adheres to the same format and logic as the D-Bus
  machine ID"
  ([machine-id(5)](https://github.com/systemd/systemd/blob/main/man/machine-id.xml)).
- When it is generated: the identifier is "generated from a random source during system installation or first boot", or
  "for stateless systems, it is generated during runtime during early boot if necessary"
  ([machine-id(5)](https://github.com/systemd/systemd/blob/main/man/machine-id.xml)). Installer tools may run
  `systemd-machine-id-setup` at install time, and `systemd-firstboot` initializes `/etc/machine-id` on mounted,
  unbooted system images
  ([machine-id(5)](https://github.com/systemd/systemd/blob/main/man/machine-id.xml),
  [systemd-machine-id-setup(1)](https://github.com/systemd/systemd/blob/main/man/systemd-machine-id-setup.xml)).
- Fallback sources when missing or empty: during initialization, `systemd` and `systemd-machine-id-setup` try existing
  or externally supplied sources before falling back to a random UUID: `/run/machine-id`, `/var/lib/dbus/machine-id`,
  the `system.machine_id` credential or `container_uuid`, the KVM DMI `product_uuid` / `-uuid` option or devicetree
  `vm,uuid`, the Xen hypervisor UUID, and finally a randomly generated UUID; `systemd.machine_id=` or `--machine-id=`
  overrides the stored file. For KVM `-uuid`, the manual warns: "The caller must ensure that the UUID passed is
  sufficiently unique and is different for every booted instance of the VM"
  ([machine-id(5)](https://github.com/systemd/systemd/blob/main/man/machine-id.xml),
  [systemd-machine-id-setup(1)](https://github.com/systemd/systemd/blob/main/man/systemd-machine-id-setup.xml)).
- Stability across boots: once set, the machine ID "stays constant for all subsequent boots." "The machine ID does not
  change based on local or network configuration or when hardware is replaced"
  ([machine-id(5)](https://github.com/systemd/systemd/blob/main/man/machine-id.xml)). When `/etc` is initially
  read-only during early boot and `/etc/machine-id` has no valid ID, `systemd` mounts a transient ID from a memory file
  system (`tmpfs`) over `/etc/machine-id`, and `systemd-machine-id-commit.service` later invokes
  `systemd-machine-id-setup --commit` to write that transient ID to disk once `/etc` is writable so that it becomes
  permanent
  ([systemd-machine-id-commit.service(8)][src-5],
  [systemd-machine-id-setup(1)](https://github.com/systemd/systemd/blob/main/man/systemd-machine-id-setup.xml)).
- Behaviour on a clone without reset: if a disk image or virtual machine is cloned while `/etc/machine-id` holds a
  valid committed ID, every clone keeps that ID. Systemd's image-building guide states directly: "If this file is not
  reset, and carries a valid ID every instance of the system will come up with the same ID"
  ([BUILDING_IMAGES.md](https://github.com/systemd/systemd/blob/main/docs/BUILDING_IMAGES.md)).
- What systemd prescribes for an image or clone (four states of `/etc/machine-id`):
  - **Committed (valid 32-character ID present):** the system is past first boot and keeps the stored ID across boots
    and clones ([machine-id(5)](https://github.com/systemd/systemd/blob/main/man/machine-id.xml),
    [BUILDING_IMAGES.md](https://github.com/systemd/systemd/blob/main/docs/BUILDING_IMAGES.md)).
  - **Sealed as `uninitialized\n`:** `BUILDING_IMAGES.md` prescribes "Remove the `/etc/machine-id` file or write the
    string `uninitialized\n` into it. ... Only when it is reset it will be auto-generated on first boot and thus be
    truly unique" ([BUILDING_IMAGES.md](https://github.com/systemd/systemd/blob/main/docs/BUILDING_IMAGES.md)). A file
    containing `uninitialized` triggers first-boot semantics (`ConditionFirstBoot=yes`); `systemd` overmounts a
    temporary file with a newly generated ID and writes it to disk after `first-boot-complete.target`
    ([machine-id(5)](https://github.com/systemd/systemd/blob/main/man/machine-id.xml)).
  - **Empty file (0 bytes):** for generic images used on multiple machines (such as containers or cloud images),
    `machine-id(5)` states the file "should be either missing or an empty file in the generic file system image", and
    "Having an empty file in place is recommended because it allows a temporary file to be bind-mounted over the real
    file" when `/etc` or the image is read-only. An empty file does not trigger first-boot semantics, but `systemd`
    still generates an ID, bind-mounts it over `/etc/machine-id`, and tries to commit it to disk if `/etc` becomes
    writable ([machine-id(5)](https://github.com/systemd/systemd/blob/main/man/machine-id.xml)).
  - **Absent (missing):** treated as a first boot; `systemd` writes `uninitialized\n`, overmounts a temporary file with
    the new ID, and commits the real ID after `first-boot-complete.target`. "It is an error if the file system is
    read-only and does not contain a (possibly empty) `/etc/machine-id` file"
    ([machine-id(5)](https://github.com/systemd/systemd/blob/main/man/machine-id.xml)).
- Virtual-machine preparation tooling: `virt-sysprep` ("Reset, unconfigure or customize a virtual machine so clones can
  be made") enables its `machine-id` operation by default ("Remove the local machine ID") for Linux guests; it notes
  that `virt-sysprep` does not work on Microsoft Windows guests
  ([virt-sysprep(1)](https://libguestfs.org/virt-sysprep.1.html)).

## macOS — `IOPlatformUUID`

- What it is: in Apple's IOKit framework, `kIOPlatformUUIDKey` is defined as `"IOPlatformUUID"` (`OSString`) with the
  header comment `property of root that describes the machine's UUID as a string`
  ([IOKitKeys.h](https://github.com/apple-oss-distributions/xnu/blob/main/iokit/IOKit/IOKitKeys.h)). Apple's official
  documentation lists `kIOPlatformUUIDKey` in IOKit since macOS 10.5 (`var kIOPlatformUUIDKey: String { get }` in
  Swift; `#define kIOPlatformUUIDKey` in Objective-C), with no abstract or discussion text
  ([kIOPlatformUUIDKey JSON](https://developer.apple.com/tutorials/data/documentation/iokit/kioplatformuuidkey.json),
  [human page](https://developer.apple.com/documentation/iokit/kioplatformuuidkey)). Apple's archived Technical Note
  TN1103 ("Uniquely Identifying a Macintosh Computer") covers `IOPlatformSerialNumber` and the built-in Ethernet/Wi-Fi
  MAC address and does not mention `IOPlatformUUID`
  ([TN1103](https://developer.apple.com/library/archive/technotes/tn1103/_index.html)).
- How `ioreg` reads it: `ioreg` "displays the I/O Kit registry. It shows the hierarchical registry structure as an
  inverted tree." The flags used by the ledger (`ioreg -rd1 -c IOPlatformExpertDevice`) show subtrees rooted by objects
  matching the class (`-r`), limit traversal to depth 1 so "only (sub)tree root nodes; children will not be shown"
  (`-d 1`), and filter properties to instances of `IOPlatformExpertDevice` (`-c`)
  ([ioreg(8)](https://github.com/apple-oss-distributions/IOKitTools/blob/main/ioreg.tproj/ioreg.8)).
- Where it is exposed at runtime: `IOPlatformExpertDevice` is the `generic root nub of service tree` (`class
  IOPlatformExpertDevice : public IOService`) in the in-memory I/O Kit registry; `IOPlatformExpert.h` declares
  `generatePlatformUUID()` on `IOPlatformExpertDevice` and `publishPlatformUUIDAndSerial()` on `IOPlatformExpert`
  ([IOPlatformExpert.h](https://github.com/apple-oss-distributions/xnu/blob/main/iokit/IOKit/IOPlatformExpert.h)).
  During `IOPlatformExpert::start()`, non-`x86_64` targets call `publishPlatformUUIDAndSerial()`
  ([IOPlatformExpert.cpp](https://github.com/apple-oss-distributions/xnu/blob/main/iokit/Kernel/IOPlatformExpert.cpp)).
- Where the backing value is persistently stored: **not established by readable primary Apple sources.** Neither
  `kIOPlatformUUIDKey`, `ioreg(8)`, nor TN1103 states where the underlying UUID is stored persistently (for example
  firmware, NVRAM, SMBIOS, or disk) or how it behaves across reinstalls or hardware repairs. The implementations of
  `publishPlatformUUIDAndSerial()` and `generatePlatformUUID()` in `IOPlatformExpert.cpp` lie past line 1000, which was
  truncated in GitHub's web view while `raw.githubusercontent.com` timed out (see below).
- What happens to `IOPlatformUUID` on a clone of a virtual machine: **not established by a primary source of Apple (or
  by any virtual-machine vendor naming `IOPlatformUUID`).** No Apple documentation states whether cloning a macOS
  virtual machine preserves or changes `IOPlatformUUID`.
- What Apple's Virtualization framework prescribes for macOS virtual machines on Apple silicon:
  - `VZMacMachineIdentifier` is "A unique identifier for a VM." "This value uniquely identifies a virtual Mac hardware
    instance. Two VMs running concurrently shouldn't use the same identifier." Its binary `dataRepresentation` can be
    serialized to disk and recreated with `init(dataRepresentation:)`
    ([VZMacMachineIdentifier JSON][src-6],
    [human page](https://developer.apple.com/documentation/virtualization/vzmacmachineidentifier)).
  - `VZMacPlatformConfiguration` states: "When you save a VM to disk and load it again, you must restore the
    `hardwareModel`, `machineIdentifier` and `auxiliaryStorage` properties to their original values. If you create
    multiple VMs from the same configuration, each should have a unique `auxiliaryStorage` and `machineIdentifier`"
    ([VZMacPlatformConfiguration JSON][src-7],
    [human page](https://developer.apple.com/documentation/virtualization/vzmacplatformconfiguration)).
  - Apple's Apple-silicon macOS VM guide stores `MachineIdentifier` as a file in the VM bundle alongside the disk
    image, and its shared-base-image sample creates a new `VZMacMachineIdentifier()` for each VM ("Each VM needs its own
    machine identifier and auxiliary storage")
    ([Running macOS in a VM JSON][src-8],
    [human page][src-9]).
  - None of these Virtualization framework pages mentions `IOPlatformUUID`, so they do not establish from a primary
    Apple source whether `IOPlatformUUID` inside a macOS guest is derived from `VZMacMachineIdentifier`.

## Virtual machine cloning across hypervisors

Virtual-machine vendor documentation shows that cloning behaviour for virtual hardware/SMBIOS UUIDs is hypervisor- and
option-dependent, while guest-disk state is copied unless guest preparation runs:

- **VMware (Workstation / ESXi):** each VM receives a 128-bit UUID (`uuid.bios`) "stored in the SMBIOS system
  information descriptor". When a VM's configuration file moves to a new path, VMware asks whether the VM was moved or
  copied ("I moved it" vs "I copied it", or `Create` / `Keep` / `Always Create` / `Always Keep`). VMware prescribes:
  "If you copied this virtual machine to a new location, you should create a new UUID", because otherwise "the copy of
  the virtual machine is using the same UUID as the original virtual machine." Resuming a copied suspended VM keeps the
  original UUID until the next reboot
  ([Broadcom KB 320246][src-10]).
- **Oracle VM VirtualBox:** `VBoxManage modifyvm --hardware-uuid` specifies the UUID presented "in memory tables
  (DMI/SMBIOS), hardware, and VM properties", and its Section 8.10 note states: "By default this hardware UUID is the
  same as the VM UUID. Cloning a VM and the teleporting feature automatically preserve the hardware UUID value."
  Section 8.11 (`VBoxManage clonevm`) documents `--options=KeepHwUUIDs`: "Specifies that the new clone reuses the
  hardware IDs from the existing VM. By default, new UUIDs are used"
  ([VirtualBox Manual ch. 8](https://www.virtualbox.org/manual/ch08.html)).
- **Parallels Desktop for Mac:** the Parallels Desktop manual states "A clone is a separate virtual machine fully
  identical to the original one" without naming UUIDs or macOS guests
  ([Parallels manual][src-11]).
  The CLI `prlctl clone` ("Clones (makes an exact copy of) a specified virtual machine") offers an opt-in
  `--regenerate-src-uuid` flag ("Regenerate the virtual machine source ID (the SMBIOS product ID will also be
  changed)"), with no mention of `IOPlatformUUID`
  ([Parallels CLI reference][src-12]).
- **UTM:** documents that the Apple Virtualization backend "is the only way to run macOS virtualized on Apple Silicon",
  with no documentation on cloning or `IOPlatformUUID`
  ([UTM Settings (Apple)](https://docs.getutm.app/settings-apple/settings-apple/),
  [UTM Virtualization](https://docs.getutm.app/settings-apple/virtualization/)).

## Comparison

| Aspect | Windows (`MachineGuid`) | Linux (`/etc/machine-id`) | macOS (`IOPlatformUUID`) |
| --- | --- | --- | --- |
| Primary definition of identifier | Not established (no Microsoft Learn or Support doc defines `HKLM\SOFTWARE\Microsoft\Cryptography\MachineGuid`) | Established (`machine-id(5)`: 32 lowercase hex chars + newline, 128-bit, non-zero) | Established (`IOKitKeys.h`, `kIOPlatformUUIDKey`, `ioreg(8)`: `OSString` property on `IOPlatformExpertDevice`) |
| When created | Not established | Established (installation or first boot; early boot on stateless systems) | Not established beyond runtime publication (`IOPlatformExpert::start()`) |
| Stability across boots | Not established for `MachineGuid` (`HKEY_LOCAL_MACHINE\Software` is an on-disk hive loaded at startup) | Established (constant for all subsequent boots once committed; unchanged by config or hardware replacement) | Not established by readable primary Apple sources |
| Persistent backing storage | `HKEY_LOCAL_MACHINE\Software` hive in `%SystemRoot%\System32\Config\Software` | File `/etc/machine-id` on disk (committed from `tmpfs` if `/etc` starts read-only) | In-memory I/O Kit registry at runtime; persistent backing store not established |
| Unprepared VM/disk clone | Not established for `MachineGuid` by name (raw disk copy duplicates the `Software` hive) | Established: keeps the same ID if `/etc/machine-id` is not reset (`BUILDING_IMAGES.md`) | Not established by a primary source of Apple or any VM vendor naming `IOPlatformUUID` |
| Vendor/project prescription for cloning or imaging | Generalize before capture with `Sysprep /generalize` (`/mode:vm` for VHDs); copying without it is unsupported | Remove `/etc/machine-id`, write `uninitialized\n`, or leave empty in generic images; `virt-sysprep` removes it by default | Apple Virtualization prescribes a unique `VZMacMachineIdentifier` and `auxiliaryStorage` per VM; VMware/VirtualBox/Parallels hardware-UUID behaviour varies by hypervisor and option |

## Alignment with the specification statements

- **"The installation identifier is `MachineGuid` of the Windows registry, `/etc/machine-id` on Linux, and
  `IOPlatformUUID` of `ioreg` on macOS"** (`docs/spec/architecture.md`): accurately describes what
  `src/ai_effort_ledger/platform/identity.py` reads, and primary sources confirm the Linux and macOS definitions. For
  Windows, `HKLM\SOFTWARE\Microsoft\Cryptography\MachineGuid` has no formal Microsoft reference documentation backing
  its contract.
- **"A clone of a virtual machine keeps the installation identifier"** (`docs/spec/ingestion.md`, pre-review-4 wording;
  updated to "can keep" in review 4): primary sources
  establish this only for an **unreset** Linux VM whose `/etc/machine-id` already holds a committed ID. For prepared
  images, systemd prescribes resetting `/etc/machine-id` (and `virt-sysprep` removes it by default), and Microsoft
  forbids copying a Windows image without `Sysprep /generalize` (while not documenting `MachineGuid` itself). For
  macOS, no primary source establishes what happens to `IOPlatformUUID` on a VM clone, and Apple Virtualization plus
  major hypervisors document that VM machine/hardware UUIDs may be either preserved or regenerated depending on the
  hypervisor and clone option.

## Sources that could not be opened or were truncated

- `https://www.freedesktop.org/software/systemd/man/latest/machine-id.html`: blocked by domain safety verification in
  the fetch tool. Replaced by the upstream systemd XML manual sources on `github.com/systemd/systemd`.
- Red Hat Enterprise Linux 9 virtualization cloning chapter (returned HTTP 403 Forbidden; not cited):
  `https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_and_managing_virtualization/cloning-virtual-machines_configuring-and-managing-virtualization`
- `https://raw.githubusercontent.com/apple-oss-distributions/xnu/main/iokit/Kernel/IOPlatformExpert.cpp`: connection
  timed out. The GitHub web view of `IOPlatformExpert.cpp` renders only roughly the first 1000 of 2368 lines, so the
  bodies of `publishPlatformUUIDAndSerial()` and `generatePlatformUUID()` could not be read.
- `https://learn.microsoft.com/en-us/windows/privacy/required-diagnostic-events-fields-windows-11-24h2` (752,707
  characters) and `.../required-diagnostic-events-fields-windows-11-26h1` (700,043 characters): truncated at 100,000
  characters; `MachineGuid` did not appear in the first 100,000 characters of either page.
- `https://developer.apple.com/documentation/iokit/kioplatformuuidkey`: HTML page contains only the `<title>` (SPA);
  full documentation data was read from Apple's official JSON endpoint under `developer.apple.com/tutorials/data/`.

[src-1]: https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/sysprep-command-line-options
[src-2]: https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/sysprep--system-preparation--overview
[src-3]: https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/sysprep--generalize--a-windows-installation
[src-4]: https://learn.microsoft.com/en-us/troubleshoot/windows-server/setup-upgrade-and-drivers/windows-installations-disk-duplication
[src-5]: https://github.com/systemd/systemd/blob/main/man/systemd-machine-id-commit.service.xml
[src-6]: https://developer.apple.com/tutorials/data/documentation/virtualization/vzmacmachineidentifier.json
[src-7]: https://developer.apple.com/tutorials/data/documentation/virtualization/vzmacplatformconfiguration.json
[src-8]: https://developer.apple.com/tutorials/data/documentation/virtualization/running-macos-in-a-virtual-machine-on-apple-silicon.json
[src-9]: https://developer.apple.com/documentation/virtualization/running-macos-in-a-virtual-machine-on-apple-silicon
[src-10]: https://knowledge.broadcom.com/external/article/320246/changing-or-keeping-a-uuid-for-a-moved-v.html
[src-11]: https://docs.parallels.com/landing/pdfm-ug/parallels-desktop-for-mac-27-users-guide/advanced-topics/working-with-virtual-machines/cloning-a-virtual-machine
[src-12]: https://docs.parallels.com/landing/parallels-desktop-developers-guide/command-line-interface-utility/manage-virtual-machines-from-cli/general-virtual-machine-management/clone-a-virtual-machine

## Sources

| Fact | Source | Address | Accessed | Quote | Confidence |
| --- | --- | --- | --- | --- | --- |
| Windows `HKEY_LOCAL_MACHINE\Software` is an on-disk hive loaded at OS startup | Microsoft Learn — Registry Hives | https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-hives | 2026-12-03 | "supporting files loaded into memory when the operating system is started" | high |
| Windows cloning without `Sysprep /generalize` is unsupported; `/generalize` removes unique system info; `/mode:vm` generalizes a VHD | Microsoft Learn — Sysprep Command-Line Options | https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/sysprep-command-line-options | 2026-12-03 | "Sysprep removes all unique system information from the Windows installation." | high |
| Moving or copying a Windows image without generalizing is unsupported | Microsoft Learn — Sysprep (System Preparation) Overview | https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/sysprep--system-preparation--overview | 2026-12-03 | "Moving or copying a Windows image to a different PC without generalizing the PC is not supported." | high |
| Duplicated/imaged Windows requires Sysprep before capture; SID plus other unlisted components must be cleaned up | Microsoft Learn — System preparation for duplicated or imaged Windows installations (KB 314828) | https://learn.microsoft.com/en-us/troubleshoot/windows-server/setup-upgrade-and-drivers/windows-installations-disk-duplication | 2026-12-03 | "it is required that the System Preparation (Sysprep) tool is used before the capture of the image." | high |
| Generalizing a Windows image removes computer-specific information before deployment | Microsoft Learn — Sysprep (Generalize) a Windows installation | https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/sysprep--generalize--a-windows-installation | 2026-12-03 | "Before you can deploy a Windows image to new PCs, you have to first generalize the image." | high |
| Any method of moving or copying a Windows image requires `sysprep /generalize` | Microsoft Learn — generalize configuration pass | https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/generalize | 2026-12-03 | "Any method of moving or copying a Windows image to a new computer must be prepared with the sysprep /generalize command." | high |
| Azure distinguishes generalized VM images from specialized images that retain machine-specific information | Microsoft Learn — Deprovision or generalize a VM before creating an image | https://learn.microsoft.com/en-us/azure/virtual-machines/generalize | 2026-12-03 | "Azure Compute Gallery supports specialized images that retain machine specific information." | high |
| Linux `/etc/machine-id` format, generation at install or first boot, boot/hardware stability, and generic-image states | systemd — `machine-id(5)` (`man/machine-id.xml`) | https://github.com/systemd/systemd/blob/main/man/machine-id.xml | 2026-12-03 | "a single newline-terminated, hexadecimal, 32-character, lowercase ID" / "stays constant for all subsequent boots." | high |
| Linux `systemd-machine-id-setup` fallback chain (including KVM `-uuid` uniqueness warning) and `--commit` | systemd — `systemd-machine-id-setup(1)` (`man/systemd-machine-id-setup.xml`) | https://github.com/systemd/systemd/blob/main/man/systemd-machine-id-setup.xml | 2026-12-03 | "The caller must ensure that the UUID passed is sufficiently unique and is different for every booted instance of the VM." | high |
| Linux early-boot commit of transient `/etc/machine-id` from memory file system to disk once `/etc` is writable | systemd — `systemd-machine-id-commit.service(8)` (`man/systemd-machine-id-commit.service.xml`) | https://github.com/systemd/systemd/blob/main/man/systemd-machine-id-commit.service.xml | 2026-12-03 | "an early boot service responsible for committing transient /etc/machine-id files to a writable disk file system." | high |
| Linux clone keeps `/etc/machine-id` if not reset; systemd prescribes removing it or writing `uninitialized\n` | systemd — `Building OS Images` (`docs/BUILDING_IMAGES.md`) | https://github.com/systemd/systemd/blob/main/docs/BUILDING_IMAGES.md | 2026-12-03 | "If this file is not reset, and carries a valid ID every instance of the system will come up with the same ID" | high |
| Linux VM image preparation tool removes local machine ID by default (does not work on Windows) | libguestfs — `virt-sysprep(1)` | https://libguestfs.org/virt-sysprep.1.html | 2026-12-03 | "Remove the local machine ID." / "(Virt-sysprep does not work on Microsoft Windows guests.)" | high |
| macOS `kIOPlatformUUIDKey` IOKit constant exists since macOS 10.5 (no prose discussion) | Apple Developer Documentation — `kIOPlatformUUIDKey` (JSON data) | https://developer.apple.com/tutorials/data/documentation/iokit/kioplatformuuidkey.json | 2026-12-03 | `"title": "kIOPlatformUUIDKey"`, `"name": "macOS", "introducedAt": "10.5"` | high |
| macOS `kIOPlatformUUIDKey` is `"IOPlatformUUID"` (`OSString`), a root property describing the machine's UUID | Apple Open Source XNU — `iokit/IOKit/IOKitKeys.h` | https://github.com/apple-oss-distributions/xnu/blob/main/iokit/IOKit/IOKitKeys.h | 2026-12-03 | `// property of root that describes the machine's UUID as a string` | high |
| macOS `IOPlatformExpertDevice` is the root nub of the I/O Kit service tree and declares `generatePlatformUUID()` | Apple Open Source XNU — `iokit/IOKit/IOPlatformExpert.h` | https://github.com/apple-oss-distributions/xnu/blob/main/iokit/IOKit/IOPlatformExpert.h | 2026-12-03 | `/* generic root nub of service tree */` | high |
| macOS `IOPlatformExpert::start()` invokes `publishPlatformUUIDAndSerial()` on non-x86_64 targets | Apple Open Source XNU — `iokit/Kernel/IOPlatformExpert.cpp` (lines 1–1000) | https://github.com/apple-oss-distributions/xnu/blob/main/iokit/Kernel/IOPlatformExpert.cpp | 2026-12-03 | `publishPlatformUUIDAndSerial();` | medium |
| macOS `ioreg` displays the I/O Kit registry; `-r`, `-d 1`, `-c` restrict output to matching root objects | Apple Open Source IOKitTools — `ioreg(8)` (`ioreg.8`) | https://github.com/apple-oss-distributions/IOKitTools/blob/main/ioreg.tproj/ioreg.8 | 2026-12-03 | "displays the I/O Kit registry. It shows the hierarchical registry structure as an inverted tree." | high |
| Apple TN1103 covers `IOPlatformSerialNumber` and MAC address and does not mention `IOPlatformUUID` | Apple Developer Documentation Archive — Technical Note TN1103 | https://developer.apple.com/library/archive/technotes/tn1103/_index.html | 2026-12-03 | "starting with Panther, the serial number is presented in the property IOPlatformSerialNumber" | high |
| Apple Virtualization `VZMacMachineIdentifier` uniquely identifies a virtual Mac hardware instance (no mention of `IOPlatformUUID`) | Apple Developer Documentation — `VZMacMachineIdentifier` (JSON data) | https://developer.apple.com/tutorials/data/documentation/virtualization/vzmacmachineidentifier.json | 2026-12-03 | "This value uniquely identifies a virtual Mac hardware instance. Two VMs running concurrently shouldn't use the same identifier." | high |
| Apple Virtualization `VZMacPlatformConfiguration` prescribes unique `auxiliaryStorage` and `machineIdentifier` per VM | Apple Developer Documentation — `VZMacPlatformConfiguration` (JSON data) | https://developer.apple.com/tutorials/data/documentation/virtualization/vzmacplatformconfiguration.json | 2026-12-03 | "If you create multiple VMs from the same configuration, each should have a unique auxiliaryStorage and machineIdentifier." | high |
| Apple's Apple-silicon macOS VM sample stores `MachineIdentifier` in the VM bundle and creates a new one per VM | Apple Developer Documentation — Running macOS in a virtual machine on Apple silicon (JSON data) | https://developer.apple.com/tutorials/data/documentation/virtualization/running-macos-in-a-virtual-machine-on-apple-silicon.json | 2026-12-03 | "Each VM needs its own machine identifier and auxiliary storage." | high |
| VMware exposes `uuid.bios` in SMBIOS and prompts Moved vs Copied; copied VMs should create a new UUID | Broadcom / VMware Knowledge Base — KB 320246 | https://knowledge.broadcom.com/external/article/320246/changing-or-keeping-a-uuid-for-a-moved-v.html | 2026-12-03 | "If you copied this virtual machine to a new location, you should create a new UUID" | high |
| VirtualBox `clonevm` generates new hardware UUIDs by default unless `KeepHwUUIDs` is set (`modifyvm` note says cloning preserves configured hardware UUID) | Oracle VM VirtualBox User Manual — Chapter 8 (`VBoxManage`) | https://www.virtualbox.org/manual/ch08.html | 2026-12-03 | "Specifies that the new clone reuses the hardware IDs from the existing VM. By default, new UUIDs are used." | high |
| Parallels Desktop GUI clone produces a VM identical to the original (no mention of UUID or macOS) | Parallels Desktop for Mac 27 User's Guide — Cloning a Virtual Machine | https://docs.parallels.com/landing/pdfm-ug/parallels-desktop-for-mac-27-users-guide/advanced-topics/working-with-virtual-machines/cloning-a-virtual-machine | 2026-12-03 | "A clone is a separate virtual machine fully identical to the original one." | high |
| Parallels `prlctl clone` makes an exact copy and provides opt-in `--regenerate-src-uuid` (changes SMBIOS product ID) | Parallels Desktop Developer's Guide — `prlctl clone` | https://docs.parallels.com/landing/parallels-desktop-developers-guide/command-line-interface-utility/manage-virtual-machines-from-cli/general-virtual-machine-management/clone-a-virtual-machine | 2026-12-03 | "Regenerate the virtual machine source ID (the SMBIOS product ID will also be changed)." | high |
| UTM uses Apple Virtualization for macOS on Apple silicon and has no cloning or `IOPlatformUUID` documentation | UTM Documentation — Settings (Apple) | https://docs.getutm.app/settings-apple/settings-apple/ | 2026-12-03 | "It is the only way to run macOS virtualized on Apple Silicon." | high |
