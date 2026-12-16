# Reproducible run of the Parkinson's subject-leakage example.
# unar extracts the RAR that the UCI zip ships around the CSV.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends unar make \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt requirements-notebooks.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-notebooks.txt \
    && pip check

COPY . .

CMD ["make", "run"]
