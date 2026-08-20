# Use lightweight Node 24
FROM node:24-alpine

# Set the working directory inside the container
WORKDIR /usr/src/app

# Copy dependency files
COPY package.json yarn.lock ./

# Install all packages
RUN yarn install --frozen-lockfile

# Copy all project code into the container
COPY . .

# Generate Prisma client (since the output is configured in the src folder, this step is required)
RUN npx prisma generate

# Build the NestJS project
RUN yarn build

# Expose port 3000
EXPOSE 3000

# Command to run the server in production mode
CMD ["sh", "-c", "npx prisma db push --accept-data-loss && node dist/src/main.js"]