/*
 * XCPM plugin-type for the i7-6700. The DSDT declares the processors as
 * \_PR.CPU0..CPU7 and CPU0 has no _DSM of its own (checked 2026-12-19).
 */
DefinitionBlock ("", "SSDT", 2, "AMTHST", "CpuPlug", 0x00003000)
{
    External (_PR_.CPU0, ProcessorObj)

    Scope (\_PR.CPU0)
    {
        If (_OSI ("Darwin"))
        {
            Method (_DSM, 4, NotSerialized)
            {
                If ((Arg2 == Zero))
                {
                    Return (Buffer (One) { 0x03 })
                }

                Return (Package (0x02)
                {
                    "plugin-type",
                    One
                })
            }
        }
    }
}
