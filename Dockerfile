# 1. Base Image: Use Python 3.11 on Alpine Linux for a minimal footprint
FROM python:3.11-alpine

# 2. System Dependencies: Install Tor network package
# --no-cache keeps the image size small by not storing the package index
RUN apk add --no-cache tor

# 3. Workspace Setup
WORKDIR /app

# 4. Python Dependencies: Copy and install requirements first (to cache this layer)
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Source Code: Copy the rest of the application
COPY app/ .

# 6. Entrypoint Script Generation
# - Configure Tor to listen only on localhost (127.0.0.1:9050) for security.
# - Start Tor process in the background (&).
# - Execute the Python bot script in the foreground.
RUN echo -e '#!/bin/sh\n\
echo "SocksPort 127.0.0.1:9050" > /etc/tor/torrc\n\
tor &\n\
python bot.py\n\
' > /entrypoint.sh && chmod +x /entrypoint.sh

# 7. Execution: Run the entrypoint script when the container starts
CMD ["/entrypoint.sh"]
