FROM jenkins/ssh-agent:jdk21

USER root

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       git curl python3 python3-pip python3-venv \
    && rm -rf /var/lib/apt/lists/*
