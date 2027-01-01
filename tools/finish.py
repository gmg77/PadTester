"""Copies the built ROM and writes the right checksum in its header. Usage: python finish.py <rom.bin> <output.bin>"""
import sys
b=bytearray(open(sys.argv[1],'rb').read());b[0x18E:0x190]=(sum(int.from_bytes(b[i:i+2],'big') for i in range(0x200,len(b),2))&0xFFFF).to_bytes(2,'big');open(sys.argv[2],'wb').write(b);print(len(b),'bytes, checksum',b[0x18E:0x190].hex())
