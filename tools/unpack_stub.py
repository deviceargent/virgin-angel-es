"""Run the original EXEPACK stub of M.EXE inside Unicorn (16-bit real mode).

Evidence rule: we do not reimplement the packer's decoder by guesswork.  We
execute the engine's own unpacker code and dump the image it produces, so the
result is the program the game actually runs (modulo DOS services, which the
stub only uses to print an error and exit).
"""
import struct
import sys

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.x86_const import (
    UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_ES, UC_X86_REG_SS,
    UC_X86_REG_SP, UC_X86_REG_AX, UC_X86_REG_BP, UC_X86_REG_IP, UC_X86_REG_BX,
    UC_X86_REG_CX, UC_X86_REG_DX, UC_X86_REG_SI, UC_X86_REG_DI,
)

PATH = r"C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es\work\extract\V_ANGEL\M       EXE"
OUT = r"C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es\work\M_unpacked.bin"

if len(sys.argv) > 1:
    PATH = sys.argv[1]
if len(sys.argv) > 2:
    OUT = sys.argv[2]

LOAD_SEG = 0x1000
STUB_OFF = 0xC97  # e_cs from the packed header
IP = 0x10

d = open(PATH, 'rb').read()
hdr_size = struct.unpack_from('<H', d, 8)[0] * 16
img = d[hdr_size:]
e_ss = struct.unpack_from('<H', d, 14)[0]
e_sp = struct.unpack_from('<H', d, 16)[0]

uc = Uc(UC_ARCH_X86, UC_MODE_16)
uc.mem_map(0, 0x110000)
uc.mem_write(LOAD_SEG * 16, img)

base_cs = LOAD_SEG + STUB_OFF
uc.reg_write(UC_X86_REG_CS, base_cs)
uc.reg_write(UC_X86_REG_IP, IP)
uc.reg_write(UC_X86_REG_SS, LOAD_SEG + e_ss)
uc.reg_write(UC_X86_REG_SP, e_sp)
uc.reg_write(UC_X86_REG_DS, LOAD_SEG - 0x10)
uc.reg_write(UC_X86_REG_ES, LOAD_SEG - 0x10)
uc.reg_write(UC_X86_REG_AX, 0)

state = {'n': 0, 'stop': None, 'writes': 0}

TARGET_LJMP = None  # discovered dynamically
END_MARK = None


def on_code(uc, address, size, user):
    state['n'] += 1
    if state['n'] % 2000000 == 0:
        print('... %d insns at %05X' % (state['n'], address), flush=True)
    if state['n'] > 40000000:
        state['stop'] = 'too-many-insns'
        return False
    # int 21h / int 3Fh etc: the stub only prints an error here
    if size == 2:
        try:
            b = uc.mem_read(address, 2)
        except Exception:
            return True
        if b[0] == 0xCD:
            state['stop'] = 'int %02X at %04X:%04X' % (
                b[1], uc.reg_read(UC_X86_REG_CS), address & 0xF)
            return False
    # far jump cs:[bx] = 2E FF 2F
    try:
        if uc.mem_read(address, 3)[:3] == b'\x2e\xff\x2f':
            state['stop'] = 'ljmp'
            state['cs'] = uc.reg_read(UC_X86_REG_CS)
            state['target_ip'] = struct.unpack('<H', uc.mem_read(
                (uc.reg_read(UC_X86_REG_CS) << 4) + 0))[0]
            state['target_cs'] = struct.unpack('<H', uc.mem_read(
                (uc.reg_read(UC_X86_REG_CS) << 4) + 2))[0]
            state['ss'] = uc.reg_read(UC_X86_REG_SS)
            state['sp'] = uc.reg_read(UC_X86_REG_SP)
            state['bp'] = uc.reg_read(UC_X86_REG_BP)
            return False
    except Exception:
        pass
    return True


uc.hook_add(UC_HOOK_CODE, on_code)
try:
    uc.emu_start(base_cs * 16 + IP, 0, count=40000000)
except Exception as e:
    print('emu exception:', e)
print('stop:', state['stop'], 'insns:', state['n'])
if state['stop'] == 'ljmp':
    print('stub CS at jump %04X, target CS %04X IP %04X SS %04X SP %04X BP %04X' % (
        state['cs'], state['target_cs'], state['target_ip'], state['ss'],
        state['sp'], state['bp']))
if state['stop']:
    # dump 160 KiB from the load segment: this is where the image lives
    start = LOAD_SEG << 4
    blob = uc.mem_read(start, 160 * 1024)
    open(OUT, 'wb').write(blob)
    print('wrote', OUT, len(blob), 'from linear %05X' % start)
    print('final CS %04X IP %04X DS %04X ES %04X SS %04X SP %04X' % (
        uc.reg_read(UC_X86_REG_CS), uc.reg_read(UC_X86_REG_IP),
        uc.reg_read(UC_X86_REG_DS), uc.reg_read(UC_X86_REG_ES),
        uc.reg_read(UC_X86_REG_SS), uc.reg_read(UC_X86_REG_SP)))

