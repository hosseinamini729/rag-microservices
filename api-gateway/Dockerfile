# Use the official Node.js 24 Alpine image for a lightweight footprint
FROM node:24-alpine

# Set the working directory inside the container
WORKDIR /app

# Copy the package.json and yarn.lock files first to leverage Docker cache
COPY package.json yarn.lock ./

# Install dependencies using yarn
RUN yarn install

# Copy the rest of the application code
COPY . .

# Expose port 3000 for the API Gateway
EXPOSE 3000

# Start the application in development mode with live reload
CMD ["yarn", "run", "start:dev"]