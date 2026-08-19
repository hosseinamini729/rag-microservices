# Use the official Python 3.14 lightweight image
FROM python:3.14-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file first to leverage Docker cache
COPY requirements.txt .

# Install the Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY . .

# Expose the port that the FastAPI application will run on
EXPOSE 8000

# Command to run the application using Uvicorn (Updated to point to src.main)
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]