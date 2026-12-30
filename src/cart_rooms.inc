; The kit's table of rooms: the dates, and the chart.
RoomSlice  .byte SL_MENU, SL_CHART
RoomInitLo .byte <(BiInit-1), <(BiInit-1)
RoomInitHi .byte >(BiInit-1), >(BiInit-1)
RoomWorkLo .byte <(BiWork-1), <(ChWork-1)
RoomWorkHi .byte >(BiWork-1), >(ChWork-1)
RoomKernLo .byte <(NuKernel-1), <(ChKernel-1)
RoomKernHi .byte >(NuKernel-1), >(ChKernel-1)
