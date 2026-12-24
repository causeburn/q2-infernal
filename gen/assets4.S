.section .note.GNU-stack,"",%progbits
.section .rodata
.balign 16
.globl a_scratch
a_scratch:
.incbin "gen/scratch.bin"
