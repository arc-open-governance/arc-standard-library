FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/arc-open-governance/arc-standard-library"
LABEL org.opencontainers.image.description="ARC Examiner — zero-dependency stdio MCP server & CLI for consequential agent examination and Ed25519 receipts"
LABEL org.opencontainers.image.licenses="Apache-2.0"
WORKDIR /app
COPY pyproject.toml LICENSE README.md catalog.json ./
COPY src ./src
RUN pip install --no-cache-dir --no-deps .
ENTRYPOINT ["arc-examiner"]
CMD ["mcp"]
