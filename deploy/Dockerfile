# PEARL Agent container (authorized use only)
FROM python:3.11-slim

# Install common tools (optional: comment out those you don't need)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates git jq dnsutils iputils-ping tcpdump \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy repo (expect you to mount your local repo at build time or add via ARG)
COPY ./ /app/

# Python deps
RUN pip install --no-cache-dir -r requirements.txt

# Non-root
RUN useradd -m runner
USER runner

ENV PYTHONUNBUFFERED=1
ENV WORKSPACE=/app/workspace
ENV REPORTS=/app/reports

RUN mkdir -p $WORKSPACE $REPORTS

ENTRYPOINT ["python", "-m", "pearl_agent.main"]
# Example runtime:
# docker run --rm -it --cap-add=NET_ADMIN -v $(pwd)/workspace:/app/workspace -v $(pwd)/reports:/app/reports pearl-agent:latest run --task tasks/sample_htb.yaml
