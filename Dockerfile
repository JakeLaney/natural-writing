FROM python:3.13-slim
WORKDIR /app
COPY skills ./skills
COPY server ./server
RUN useradd --system app
USER app
ENV HOST=0.0.0.0 PORT=8080 VOICES_DIR=/voices PYTHONDONTWRITEBYTECODE=1
EXPOSE 8080
HEALTHCHECK CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8080/health', timeout=3)"
CMD ["python", "server/server.py"]
