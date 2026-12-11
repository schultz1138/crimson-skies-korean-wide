"""Relocate the authored 2611 subcaption and HUD code to the 2612 Native image."""

import bisect
from pathlib import Path
import re
import struct

import pefile
from capstone import CS_GRP_CALL, CS_GRP_JUMP, CS_GRP_RET
from capstone.x86_const import X86_OP_IMM, X86_OP_MEM, X86_REG_RIP

from port_2611_host import HOST_2611, preset_decoder
from port_2611_native import add_sections, decoder, digest, finish, import_address, require

NATIVE_2611 = "b59891070df50f50219a458fa541e05f4fac93b63eb67dca5ced00d38314a0e3"
NATIVE_2612 = "c03966c930a467c9f135209421cd357ee7e80d5a44af4dccf74227f3c61f6fff"
TABLE_2611, TABLE_2612, TABLE_COUNT = 0x14571A0, 0x1459210, 2546633
PRESET_2611 = 0x2853000
TABLE_LENGTH = TABLE_COUNT * 8


class NativePort:
    def __init__(self, previous, current, host):
        self.old_raw, self.new_raw = (Path(p).read_bytes() for p in (previous, current))
        require(digest(self.old_raw) == NATIVE_2611 and digest(self.new_raw) == NATIVE_2612,
                "Unexpected Native originals")
        self.old_pe, self.new_pe = (pefile.PE(data=data, fast_load=True)
                                    for data in (self.old_raw, self.new_raw))
        self.old, self.new = (p.get_memory_mapped_image() for p in (self.old_pe, self.new_pe))
        self.base = self.old_pe.OPTIONAL_HEADER.ImageBase
        self.end = self.old_pe.OPTIONAL_HEADER.SizeOfImage
        self.shift = self.new_pe.OPTIONAL_HEADER.SizeOfImage - self.end
        self.text_start = self.old_pe.sections[0].VirtualAddress
        self.text_end = self.text_start + self.old_pe.sections[0].Misc_VirtualSize
        self.md = decoder()
        self.host = host
        self.parser = preset_decoder()
        require(self.base == self.new_pe.OPTIONAL_HEADER.ImageBase and self.shift == 0x24000,
                "Unexpected Native image layout")

        self.addresses = {}
        for (old_key, old_rva), (new_key, new_rva) in zip(
                self.dispatch(self.old, TABLE_2611), self.dispatch(self.new, TABLE_2612)):
            require(old_key == new_key, "Guest dispatch keys diverged")
            require(self.addresses.setdefault(old_rva, new_rva) == new_rva,
                    f"Ambiguous translated Native address {old_rva:#x}")
        self.anchors = sorted(self.addresses)
        self.data_rvas = {0: 0, import_address(self.old_pe, b"GetCurrentThreadId"):
                          import_address(self.new_pe, b"GetCurrentThreadId")}
        callbacks = set()
        for address in (0x100A, 0x1056, 0x1077, 0x10F9):
            old_ins = next(self.md.disasm(self.old[address:address+15], address, count=1))
            mapped = self.map_code(address)
            new_ins = next(self.md.disasm(self.new[mapped:mapped+15], mapped, count=1))
            before, after = (self.rip_target(ins) for ins in (old_ins, new_ins))
            require(before == 0x27F16D0 and old_ins.id == new_ins.id and old_ins.size == new_ins.size,
                    "Native callback access changed")
            callbacks.add(after)
        require(len(callbacks) == 1, "Native dispatcher callback no longer shared")
        self.data_rvas[0x27F16D0] = callbacks.pop()

    @staticmethod
    def dispatch(data, rva):
        return struct.iter_unpack("<II", memoryview(data)[rva:rva+TABLE_LENGTH])

    def map_code(self, address):
        if address in self.addresses:
            return self.addresses[address]
        i = bisect.bisect_left(self.anchors, address)
        require(0 < i < len(self.anchors), f"Missing dispatch neighborhood at {address:#x}")
        left, right = self.anchors[i-1:i+1]
        shift = self.addresses[left] - left
        require(shift == self.addresses[right] - right,
                f"Ambiguous dispatch neighborhood at {address:#x}")
        return address + shift

    @staticmethod
    def rip_target(ins):
        rip, = (op for op in ins.operands if op.type == X86_OP_MEM and op.mem.base == X86_REG_RIP)
        return ins.address + ins.size + rip.mem.disp

    def same_code(self, old_rva, new_rva, length):
        """Compare complete instructions, allowing only proved relative target moves."""
        if self.old[old_rva:old_rva+length] == self.new[new_rva:new_rva+length]:
            return True
        old = self.md.disasm(self.old[old_rva:old_rva+length+15],old_rva)
        new = self.md.disasm(self.new[new_rva:new_rva+length+15],new_rva)
        for a,b in zip(old,new):
            if a.id!=b.id or a.size!=b.size:
                return False
            left,right = bytearray(a.bytes),bytearray(b.bytes)
            branch = a.group(CS_GRP_CALL) or a.group(CS_GRP_JUMP)
            if branch and a.operands[0].type == X86_OP_IMM:
                if b.operands[0].type != X86_OP_IMM or self.map_code(a.operands[0].imm) != b.operands[0].imm:
                    return False
                left[a.imm_offset:a.imm_offset+a.imm_size] = bytes(a.imm_size)
                right[b.imm_offset:b.imm_offset+b.imm_size] = bytes(b.imm_size)
            elif any(o.type==X86_OP_MEM and o.mem.base==X86_REG_RIP for o in a.operands):
                if self.data_rvas.get(self.rip_target(a)) != self.rip_target(b):
                    return False
                left[a.disp_offset:a.disp_offset+a.disp_size] = bytes(a.disp_size)
                right[b.disp_offset:b.disp_offset+b.disp_size] = bytes(b.disp_size)
            if left!=right:
                return False
            if a.address+a.size>=old_rva+length:
                return True
        return False

    def port(self, previous_variant):
        raw = Path(previous_variant).read_bytes()
        pe = pefile.PE(data=raw, fast_load=True)
        variant = pe.get_memory_mapped_image()
        sections = pe.sections[6:]
        require([s.Name.rstrip(b"\0") for s in sections] in (
            [b".kradio", b".autocap"], [b".kradio", b".autocap", b".wideui", b".widesta"]),
            "Unexpected authored Native sections")
        target = add_sections(self.new_raw, self.new_pe, [
            (s.Name, s.VirtualAddress+self.shift, s.Misc_VirtualSize, s.get_data(), s.Characteristics)
            for s in sections])
        target_pe = pefile.PE(data=target, fast_load=True)

        def payload(rva, executable=False):
            return any(s.VirtualAddress <= rva < s.VirtualAddress + max(s.Misc_VirtualSize,s.SizeOfRawData)
                       and (not executable or s.Characteristics & 0x20000000) for s in sections)

        roots = set()
        routed_entries = 0
        for i, ((key, original), (variant_key, routed)) in enumerate(zip(
                self.dispatch(self.old, TABLE_2611), self.dispatch(variant, TABLE_2611))):
            require(key == variant_key, "Unexpected edited guest dispatch key")
            if routed != original:
                require(payload(routed, executable=True), "Dispatch hook points outside authored code")
                entry = target_pe.get_offset_from_rva(TABLE_2612 + i*8 + 4)
                struct.pack_into("<I", target, entry, routed+self.shift)
                roots.add(routed)
                routed_entries += 1

        hooks = []
        for match in re.finditer(rb"[\xe8\xe9]", variant[self.text_start:self.text_end]):
            rva = self.text_start + match.start()
            if self.old[rva:rva+5] == variant[rva:rva+5]:
                continue
            routed = rva + 5 + struct.unpack_from("<i", variant, rva+1)[0]
            if not payload(routed, executable=True):
                continue
            end = rva + 5
            while variant[end] == 0x90 and variant[end] != self.old[end]:
                end += 1
            mapped = self.map_code(rva)
            baseline = self.old[rva:end]
            require(self.same_code(rva,mapped,len(baseline)),
                    f"Native detour preimage changed: {rva:#x} to {mapped:#x}")
            require(sum(ins.size for ins in self.md.disasm(baseline, rva)) == len(baseline),
                    f"Native detour splits instruction at {rva:#x}")
            patch = variant[rva:rva+1]+struct.pack("<i",routed+self.shift-mapped-5)+variant[rva+5:end]
            offset = target_pe.get_offset_from_rva(mapped)
            target[offset:offset+len(patch)] = patch
            roots.add(routed)
            hooks.append((rva,end))
        expected = bytearray(self.old[self.text_start:self.text_end])
        for start, end in hooks:
            expected[start-self.text_start:end-self.text_start] = variant[start:end]
        require(expected == variant[self.text_start:self.text_end], "Unaccounted old Native text edit")
        for section in self.old_pe.sections[1:]:
            lo, hi = section.VirtualAddress, section.VirtualAddress+section.SizeOfRawData
            for start, end in ((lo,min(hi,TABLE_2611)), (max(lo,TABLE_2611+TABLE_LENGTH),hi)):
                if start < end:
                    require(variant[start:end] == self.old[start:end], "Unaccounted old Native data edit")

        touched = set()
        visited, pending = set(), list(roots)
        while pending:
            rva = pending.pop()
            while payload(rva, executable=True) and rva not in visited:
                visited.add(rva)
                ins = next(self.md.disasm(variant[rva:rva+15], rva, count=1), None)
                require(ins is not None, f"Undecodable authored code at {rva:#x}")
                branch = ins.group(CS_GRP_CALL) or ins.group(CS_GRP_JUMP)
                for operand in ins.operands:
                    if branch and operand.type == X86_OP_IMM:
                        dest = operand.imm
                        if payload(dest, executable=True):
                            pending.append(dest)
                            continue
                        require(self.text_start <= dest < self.text_end,
                                f"Authored branch outside Native text from {rva:#x}")
                        mapped = self.map_code(dest)
                        require(self.same_code(dest,mapped,8),
                                f"Native continuation preimage changed: {dest:#x} to {mapped:#x}")
                        require(ins.imm_size == 4, f"Native continuation has a short branch at {rva:#x}")
                        offset = target_pe.get_offset_from_rva(rva+self.shift) + ins.imm_offset
                        struct.pack_into("<i",target,offset,mapped-rva-self.shift-ins.size)
                        touched.add(rva)
                    elif operand.type == X86_OP_MEM and operand.mem.base == X86_REG_RIP:
                        dest = rva + ins.size + operand.mem.disp
                        if payload(dest):
                            continue
                        require(dest in self.data_rvas, f"Unmapped Native data reference {dest:#x} at {rva:#x}")
                        offset = target_pe.get_offset_from_rva(rva+self.shift) + ins.disp_offset
                        struct.pack_into("<i",target,offset,self.data_rvas[dest]-rva-self.shift-ins.size)
                        touched.add(rva)
                if ins.group(CS_GRP_RET) or ins.mnemonic in ("jmp", "int3", "ud2"):
                    break
                rva += ins.size

        wide = len(sections) == 4
        if wide:
            old_cache = PRESET_2611+6+struct.unpack_from("<i",variant,PRESET_2611+2)[0]
            before, before_meta = self.parser.emit(self.base+PRESET_2611,self.base+old_cache,HOST_2611)
            at = PRESET_2611+self.shift
            after, after_meta = self.parser.emit(self.base+at,self.base+old_cache+self.shift,self.host)
            require(variant[PRESET_2611:PRESET_2611+len(before)] == before and len(before)==len(after),
                    "Wide Native preset parser preimage or extent changed")
            require([(f["endVA"]-f["beginVA"],f["unwindHex"]) for f in before_meta["unwindFunctions"]] ==
                    [(f["endVA"]-f["beginVA"],f["unwindHex"]) for f in after_meta["unwindFunctions"]],
                    "Wide Native preset parser unwind extent changed")
            offset = target_pe.get_offset_from_rva(at)
            target[offset:offset+len(after)] = after
        return finish(target), dict(detours=len(hooks), dispatchEntries=routed_entries,
                                    guestKeys=TABLE_COUNT, shiftedBy=hex(self.shift), relocated=len(touched),
                                    decodedInstructions=len(visited), widePresetUpdated=wide)
