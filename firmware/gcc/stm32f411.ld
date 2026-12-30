/* The caller selects the Bootloader or APP partition with --defsym. */
ENTRY(Reset_Handler)
MEMORY {
  FLASH (rx) : ORIGIN = flash_start, LENGTH = flash_size
  RAM (rwx)  : ORIGIN = 0x20000000, LENGTH = 128K
}
_estack = ORIGIN(RAM) + LENGTH(RAM);
SECTIONS {
  .isr_vector : { KEEP(*(.isr_vector)) } > FLASH
  .text : {
    *(.text .text.*) *(.rodata .rodata.*)
    KEEP(*(.init)) KEEP(*(.fini))
    . = ALIGN(4);
  } > FLASH
  .ARM.extab : { *(.ARM.extab*) } > FLASH
  .ARM.exidx : {
    __exidx_start = .;
    *(.ARM.exidx*)
    __exidx_end = .;
  } > FLASH
  .preinit_array (READONLY) : {
    __preinit_array_start = .;
    KEEP(*(.preinit_array*))
    __preinit_array_end = .;
  } > FLASH
  .init_array (READONLY) : {
    __init_array_start = .;
    KEEP(*(SORT(.init_array.*))) KEEP(*(.init_array))
    __init_array_end = .;
  } > FLASH
  .fini_array (READONLY) : {
    __fini_array_start = .;
    KEEP(*(SORT(.fini_array.*))) KEEP(*(.fini_array))
    __fini_array_end = .;
  } > FLASH
  .data : {
    . = ALIGN(4);
    _sdata = .;
    *(.data .data.*)
    . = ALIGN(4);
    _edata = .;
  } > RAM AT> FLASH
  _sidata = LOADADDR(.data);
  .bss (NOLOAD) : {
    . = ALIGN(4);
    _sbss = .;
    *(.bss .bss.*) *(COMMON)
    . = ALIGN(8);
    _ebss = .;
    end = .;
    _end = .;
  } > RAM
  /* Leave at least 4 KiB for newlib and 4 KiB for the interrupt stack. */
  _heap_limit = _estack - 4096;
  ASSERT(_end + 4096 <= _heap_limit, "Insufficient RAM for libc heap and MSP")
}
