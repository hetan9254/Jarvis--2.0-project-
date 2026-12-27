FROM python:3.12-slim
WORKDIR /app
COPY server server
COPY web web
ENV JARVIS_HOST=0.0.0.0 JARVIS_DB=/data/jarvis.db JARVIS_FILES=/data/knowledge
RUN mkdir /data && useradd -r jarvis && chown jarvis /data
USER jarvis
EXPOSE 8000
CMD ["python3", "server/web.py"]
