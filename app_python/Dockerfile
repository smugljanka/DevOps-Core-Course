# Stage 1: Base build stage
FROM python:3.14-alpine AS runtime

# Prevents Python from writing pyc files to disc
ENV PYTHONDONTWRITEBYTECODE=1  
# Prevents Python from buffering stdout and stderr 
ENV PYTHONUNBUFFERED=1

RUN apk update && apk upgrade && \
    python -m pip install --no-cache-dir --upgrade pip setuptools && \
    apk cache clean

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

# 👤 Don't run as root (we'll harden this later)
RUN adduser -u 10001 -D -s /bin/sh app

WORKDIR /home/app

# 💻 App code LAST (changes often → only this layer rebuilds)
COPY --chown=app:app . .

# 🚪 Document the port
EXPOSE 8080

# 👤 numeric UID survives renames
USER 10001

# 🚀 Use exec form (PID 1 = your app → signals work)
CMD ["python", "app.py"]