FROM python:3.8-bookworm

# Create an unprivileged user for safety
RUN useradd -m runner
WORKDIR /work

# Common libs you expect most jobs to use
COPY requirements.txt /tmp/base-reqs.txt
RUN pip install --no-cache-dir -r /tmp/base-reqs.txt

# Entry helper that will run user code
COPY run_code.sh /usr/local/bin/run_code.sh
RUN chmod +x /usr/local/bin/run_code.sh

# Make Python unbuffered so logs stream back immediately
ENV PYTHONUNBUFFERED=1

# Lock down a bit (you can tune further)
USER runner
