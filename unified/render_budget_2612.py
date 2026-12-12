# SPDX-License-Identifier: MIT
"""Build an offline, narrowly scoped candidate for 2612.708.1100.0.

Import this module with the matching project's unified/ on sys.path.
Input is a verified 2612 original. No installed image or process is edited.
"""
import hashlib
import struct
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone.x86_const import X86_OP_MEM, X86_REG_RIP
from keystone import Ks, KS_ARCH_X86, KS_MODE_64
from port_2612_gpu import port_gpu_2612
from port_2611_native import finish, require

PRIOR='04a328368be9692d6d0875014a8b773b0473ca2e025510528ffe6e5908b9225f'
SITE=0x82e6b
LEAF=0x952000
STATE=0x978000
DIAG=STATE+0x300
OLD=1536 << 20
NEW=2048 << 20
ORIGINAL=bytes.fromhex('4881c1ffff0000')

def emit():
    # x64 leaf. Only RCX and arithmetic flags are outputs. No stack frame,
    # nonvolatile writes, external pointers or extra calls. Replay the original
    # "add rcx, 0xffff" on every exit, before stock rounds down to 64 KiB.
    asm=[
        'cmp r14d, 10','jne done',     # RenderTargetHeap only
        'cmp rcx, 0x60000000','jne done',
        'cmp r12d, 6','jne done',
    ]
    # Fail closed on any missing/inconsistent runtime selection. ID is
    # cached as preset+1. Original & final option values are full qwords.
    refs={}
    def operand(op,addr,tail=''):
        key=0x13540000+len(refs)
        refs[key]=addr
        asm.append(f'{op}[rip+{key}]{tail}')
    for off,width,value in ((0x100,'dword',12),(0x130,'dword',11),
                            (0x134,'dword',2),(0x138,'qword',1),
                            (0x140,'qword',1),(0x158,'dword',6)):
        operand(f'cmp {width} ptr ',STATE+off,', '+str(value))
        asm.append('jne done')
    operand('mov qword ptr ', DIAG, ', rcx')
    # ECX zero extends to RCX. 0x80000000 as a signed imm32 would be wrong.
    asm.append('mov ecx, 0x80000000')
    operand('mov qword ptr ', DIAG+8, ', rcx')
    asm.extend(['done:', 'add rcx, 0xffff', 'ret'])
    data=bytearray(Ks(KS_ARCH_X86,KS_MODE_64).asm('\n'.join(asm),addr=LEAF)[0])
    md=Cs(CS_ARCH_X86,CS_MODE_64)
    md.detail=True
    for i in md.disasm(bytes(data),LEAF):
        for op in i.operands:
            if op.type==X86_OP_MEM and op.mem.base==X86_REG_RIP:
                target=refs.pop(op.mem.disp)
                struct.pack_into('<i',data,i.address-LEAF+i.disp_offset,target-i.address-i.size)
    require(not refs and data.endswith(ORIGINAL+b'\xc3') and len(data)<=0x100,'Unexpected leaf')
    return bytes(data)

def port_gpu_2612_first_load(original):
    raw,proof=port_gpu_2612(original)
    require(hashlib.sha256(raw).hexdigest()==PRIOR,'Unexpected base renderer')
    pe=pefile.PE(data=raw,fast_load=True)
    require(pe.OPTIONAL_HEADER.SizeOfImage==0x979000,'Unexpected image size')
    require(pe.get_data(SITE-13,34)==bytes.fromhex(
        'e8ad470500488b4df04c8d45c84881c1ffff0000498bd24881e10000ffff48894df0'),
        'Unexpected render heap initializer')
    require(pe.get_data(0x76ab40,4)==struct.pack('<I',10) and
            pe.get_data(0x76ab68,8)==struct.pack('<Q',256<<20) and
            pe.get_data(0x76db20,17)==b'RenderTargetHeap\0','Unexpected pool 10')
    require(pe.get_section_by_rva(LEAF).Name.rstrip(b'\0')==b'.csres' and
            pe.get_section_by_rva(DIAG).Name.rstrip(b'\0')==b'.csrw' and
            pe.get_data(LEAF,0x100)==bytes(0x100) and pe.get_data(DIAG,16)==bytes(16),
            'GPU extension slots in use')
    code=emit()
    call=b'\xe8'+struct.pack('<i',LEAF-SITE-5)+b'\x90\x90'
    result=bytearray(raw)
    for rva,data in ((SITE,call),(LEAF,code)):
        off=pe.get_offset_from_rva(rva)
        result[off:off+len(data)]=data
    result=finish(result)
    proof.update(previous=PRIOR,sha256=hashlib.sha256(result).hexdigest(),
                 heapPolicy='2612 preset 11, N=6, recorded 4x MSAA option 1, pool 10, 1536 to 2048 MiB',
                 hookRvas=proof['hookRvas']+[hex(SITE)],leafRva=hex(LEAF),
                 leafBytes=len(code),diagnosticsRva=hex(DIAG),liveVerified=False)
    return result,proof
