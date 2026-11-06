# The base digest is recorded in assets/manifests/compute-worker.json.
# It supplies Python 3.12, CUDA build tools, headers and the pinned Python wheels.
FROM kangti-compute:20261105-r5

# Germinal's DAlphaBall and DSSP are native executables used after cofolding.
# Install their runtime dependencies in the worker image, not in Agent sessions.
RUN sed -i 's|http://archive.ubuntu.com/ubuntu/|https://mirrors.aliyun.com/ubuntu/|g; s|http://security.ubuntu.com/ubuntu/|https://mirrors.aliyun.com/ubuntu/|g' /etc/apt/sources.list.d/ubuntu.sources \
    && apt-get update \
    && apt-get install -y --no-install-recommends libgfortran5 libquadmath0 libgmp10 \
    && rm -rf /var/lib/apt/lists/* \
    && python3.12 -c "import ctypes; [ctypes.CDLL(lib) for lib in ('libgfortran.so.5', 'libquadmath.so.0', 'libgmp.so.10')]"
