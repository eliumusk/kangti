"""Small CUDA driver memory round trip on leased GPU 0. No ML dependencies."""
import ctypes as C
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kangti.runtime.process import gpu_lease

root = Path(__file__).resolve().parents[2]
with gpu_lease(root, [0], timeout=15, minimum_free_mb=1000) as index:
    os.environ["CUDA_VISIBLE_DEVICES"] = str(index)
    cuda = C.CDLL("libcuda.so.1")
    def check(code):
        if code:
            raise RuntimeError(f"CUDA driver error {code}")
    check(cuda.cuInit(0))
    device = C.c_int()
    check(cuda.cuDeviceGet(C.byref(device), 0))
    name = C.create_string_buffer(128)
    check(cuda.cuDeviceGetName(name, 128, device))
    ctx = C.c_void_p()
    check(cuda.cuCtxCreate_v2(C.byref(ctx), 0, device))
    ptr = C.c_uint64()
    try:
        check(cuda.cuMemAlloc_v2(C.byref(ptr), C.c_size_t(4096)))
        try:
            check(cuda.cuMemsetD8_v2(ptr, C.c_ubyte(42), C.c_size_t(4096)))
            buffer = (C.c_ubyte * 4096)()
            check(cuda.cuMemcpyDtoH_v2(buffer, ptr, C.c_size_t(4096)))
            assert all(v == 42 for v in buffer)
            print(json.dumps({"gpu_id": index, "device": name.value.decode(), "bytes": 4096,
                              "driver_memory_roundtrip": "passed", "biological_evaluation": False}))
        finally:
            check(cuda.cuMemFree_v2(ptr))
    finally:
        check(cuda.cuCtxDestroy_v2(ctx))
