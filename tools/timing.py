"""Independent Windows wait probe for a local game process. No injected hooks.
Run with the PID printed by bench.ps1. Times are relative to process creation,
not to the start of the benchmark. Sampling itself adds a small CPU load.
"""
from argparse import ArgumentParser
import ctypes as ct
from ctypes import wintypes as wt
from datetime import datetime
from pathlib import Path
from time import perf_counter, time

parser = ArgumentParser(description=__doc__)
parser.add_argument('pid',type=int)
args=parser.parse_args()
kernel=ct.WinDLL('kernel32',use_last_error=True)
kernel.OpenProcess.argtypes=(wt.DWORD,wt.BOOL,wt.DWORD)
kernel.OpenProcess.restype=wt.HANDLE
kernel.GetProcessTimes.argtypes=(wt.HANDLE,)+(ct.POINTER(ct.c_ulonglong),)*4
kernel.WaitForSingleObject.argtypes=(wt.HANDLE,wt.DWORD)
kernel.CloseHandle.argtypes=(wt.HANDLE,)
# SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION
process=kernel.OpenProcess(0x101000,False,args.pid)
if not process:
    raise ct.WinError(ct.get_last_error())


def clock_info():
    fields=[ct.c_ulonglong() for _ in range(4)]
    if not kernel.GetProcessTimes(process,*[ct.byref(f) for f in fields]):
        raise ct.WinError(ct.get_last_error())
    return fields[0].value/1e7-11644473600, (fields[2].value+fields[3].value)/1e4


try:
    created,cpu=clock_info()
    begin=perf_counter()-(time()-created)
    path=Path(__file__).resolve().parents[1]/'build'/'v3'/f'observer-{args.pid}.csv'
    print('Observer origin:',datetime.fromtimestamp(created).isoformat(),flush=True)
    with path.open('x',encoding='ascii',buffering=1) as f:
        f.write('uptime_ms,window_ms,waits,max_wait_ms,over25,game_cpu_ms,wall_drift_ms\n')
        tick=last=perf_counter()
        count=late=peak=0
        while True:
            status=kernel.WaitForSingleObject(process,10)
            now=perf_counter()
            delta=1000*(now-tick)
            peak=max(peak,delta)
            count+=1
            late+=delta>25.
            if status not in (0,258):
                raise ct.WinError(ct.get_last_error())
            if status==0 or now-last>=10 or delta>25.:
                _,charge=clock_info()
                drift=time()-created-(now-begin)
                f.write(f'{(now-begin)*1000:.2f},{(now-last)*1000:.2f},{count},{peak:.2f},{late},{charge-cpu:.2f},{drift*1000:.2f}\n')
                cpu, last=charge, now
                count=late=peak=0
            if status==0:
                break
            tick=perf_counter()
finally:
    kernel.CloseHandle(process)
