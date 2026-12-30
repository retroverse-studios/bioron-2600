; The kit's table of rooms: the title, the dates, the chart, and how it works.
RoomSlice  .byte SL_MENU, SL_DATES, SL_CHART, SL_HOW
RoomInitLo .byte <(TiInit-1), <(AskBorn-1), <(AskBorn-1), <(HowInit-1)
RoomInitHi .byte >(TiInit-1), >(AskBorn-1), >(AskBorn-1), >(HowInit-1)
RoomWorkLo .byte <(TiWork-1), <(BiWork-1), <(ChWork-1), <(HowWork-1)
RoomWorkHi .byte >(TiWork-1), >(BiWork-1), >(ChWork-1), >(HowWork-1)
RoomKernLo .byte <(TiKernel-1), <(NuKernel-1), <(ChKernel-1), <(HowKernel-1)
RoomKernHi .byte >(TiKernel-1), >(NuKernel-1), >(ChKernel-1), >(HowKernel-1)
