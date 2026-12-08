FROM python:3.12-alpine AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-alpine
WORKDIR /app
COPY --from=builder /install /usr/local
COPY main.py .

ARG APP_VERSION=local
ENV APP_VERSION=${APP_VERSION} PYTHONUNBUFFERED=1 PORT=8091
LABEL org.bstu.course="RSIOT" org.opencontainers.image.source="https://github.com/steizis/rsiot-lab07-gitops"

USER 10001:10001
EXPOSE 8091
CMD ["python", "main.py"]
