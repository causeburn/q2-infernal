.section .note.GNU-stack,"",%progbits
.section .rodata
.balign 16
.globl a_glyph
a_glyph:
.incbin "gen/glyph.bin"
.balign 16
.globl a_path
a_path:
.incbin "gen/path.bin"
.balign 16
.globl a_banner
a_banner:
.incbin "gen/banner.bin"
.balign 16
.globl a_noise
a_noise:
.incbin "gen/noise.bin"
.balign 16
.globl a_puff
a_puff:
.incbin "gen/puff.bin"
.balign 16
.globl a_fx2
a_fx2:
.incbin "gen/fx2.bin"
