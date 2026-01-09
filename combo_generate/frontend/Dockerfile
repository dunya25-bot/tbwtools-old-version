# --- Build Stage ---
FROM node:16-alpine as build

WORKDIR /app

# Declare build-time variable
ARG REACT_APP_API_KEY
ENV REACT_APP_API_KEY=${REACT_APP_API_KEY}

# Install dependencies
COPY package*.json ./
RUN npm install --force

# Copy app source
COPY . .

# Build the app (React picks up REACT_APP_* env vars from ENV)
RUN npm run build


# --- Production Stage ---
FROM nginx:alpine

# Set environment variable for Cloud Run to inject
ARG PORT=8080
ENV PORT=${PORT}

# Expose port
EXPOSE ${PORT}

# Copy built assets from build stage
COPY --from=build /app/build /usr/share/nginx/html

# Copy custom nginx config if needed
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Start nginx
CMD ["nginx", "-g", "daemon off;"]
    