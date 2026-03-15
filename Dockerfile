# Use a slim Python image
FROM python:3.12-slim

# Install system dependencies
# ffmpeg is required for audio processing
RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast dependency management
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin/:$PATH"

# Set working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies using uv
# We use --system to install into the image's python environment
RUN uv sync --frozen --no-dev

# Copy the rest of the application
COPY . .

# Expose the port the app runs on
EXPOSE 8090

# Command to run the application
# We use uv run to ensure the environment is correct
CMD ["uv", "run", "python", "app.py"]
