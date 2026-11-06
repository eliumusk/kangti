FROM kangti-compute:20261105-r4

RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-requests python3-yaml python3-packaging python3-certifi \
        python3-idna python3-six python3-pyparsing python3-pexpect \
        python3-pygments python3-boto3 python3-pip \
    && rm -rf /var/lib/apt/lists/* \
    && python3.12 -c "import attr, requests, yaml, packaging, certifi, idna, six, pyparsing, pexpect, pygments, boto3"

COPY wheels /opt/wheels
RUN python3.12 -m pip install --no-deps --target=/usr/local/lib/python3.12/dist-packages /opt/wheels/*.whl \
    && python3.12 -c "import safetensors; print(safetensors.__version__)"

RUN apt-get update && apt-get install -y --no-install-recommends python3.12-dev \
    && rm -rf /var/lib/apt/lists/* \
    && test -f /usr/include/python3.12/Python.h \
    && python3.12 --version \
    && nvcc --version \
    && ninja --version \
    && gcc --version

ENV CUDA_HOME=/usr
