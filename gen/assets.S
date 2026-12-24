.section .note.GNU-stack,"",%progbits
.section .rodata
.balign 16
.globl a_loop
a_loop:
.incbin "gen/loop.bin"
.balign 16
.globl a_fx
a_fx:
.incbin "gen/fx.bin"
.balign 16
.globl a_disc
a_disc:
.incbin "gen/disc.bin"
.balign 16
.globl a_envl
a_envl:
.incbin "gen/envl.bin"
.balign 16
.globl a_crack
a_crack:
.incbin "gen/crack.bin"
.balign 16
.globl a_front
a_front:
.incbin "gen/front.bin"
.balign 16
.globl a_sym
a_sym:
.incbin "gen/sym.bin"
.balign 16
.globl a_stamp
a_stamp:
.incbin "gen/stamp.bin"
.balign 16
.globl a_pmax
a_pmax:
.incbin "gen/pmax.bin"
.balign 16
.globl a_fbig
a_fbig:
.incbin "gen/fbig.bin"
.balign 16
.globl a_fbig_t
a_fbig_t:
.incbin "gen/fbig_t.bin"
.balign 16
.globl a_fsm
a_fsm:
.incbin "gen/fsm.bin"
.balign 16
.globl a_fsm_t
a_fsm_t:
.incbin "gen/fsm_t.bin"
