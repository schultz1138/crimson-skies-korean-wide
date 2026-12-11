"""2612 entry points for the existing renderer compatibility adapters."""

from port_2611_gpu import port_gpu
from port_2612_host import HOST_2612

GPU_SHA = 'c3b3e3d820fdbd4fdb3cdcff326c0455108b5bc1969a9bdf306b48fcfa99311d'
GPU_2612 = dict(sha=GPU_SHA, image_size=0x94e000, viewport=(0xe6509,0x88694),
                blits=(0x679b5,0xe6696), blit_target=0x661c8, rects=(0x4dba9,0x7b506),
                scaling=0x6ae03, clip=(0xe6488,0xe6496),
                # 2612 runs the resource budget through a new shared allocator.
                budget=None)


def port_gpu_2612(path):
    result, evidence = port_gpu(path, layout=GPU_2612, host=HOST_2612)
    evidence['heapPolicy'] = '2612 stock resource allocator'
    return result, evidence
