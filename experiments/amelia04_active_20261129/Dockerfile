FROM python:3.11-slim
RUN pip install --no-cache-dir 'torch==2.4.0' --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir 'numpy==1.26.4' 'scipy==1.14.1'
ENV OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
