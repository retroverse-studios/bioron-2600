; The kit's table of rooms: the title, the dates, the chart, how it works, the options, and the QR code.
RoomSlice  .byte SL_MENU, SL_DATES, SL_CHART, SL_HOW, SL_FAR, SL_QR
RoomInitLo .byte <(TiInit-1), <(AskBorn-1), <(ChInit-1), <(HowInit-1), <(OpInit-1), <(QrInit-1)
RoomInitHi .byte >(TiInit-1), >(AskBorn-1), >(ChInit-1), >(HowInit-1), >(OpInit-1), >(QrInit-1)
RoomWorkLo .byte <(TiWork-1), <(BiWork-1), <(ChWork-1), <(HowWork-1), <(OpWork-1), <(QrWork-1)
RoomWorkHi .byte >(TiWork-1), >(BiWork-1), >(ChWork-1), >(HowWork-1), >(OpWork-1), >(QrWork-1)
RoomKernLo .byte <(TiKernel-1), <(NuKernel-1), <(ChKernel-1), <(HowKernel-1), <(NuKernel-1), <(QrKernel-1)
RoomKernHi .byte >(TiKernel-1), >(NuKernel-1), >(ChKernel-1), >(HowKernel-1), >(NuKernel-1), >(QrKernel-1)
