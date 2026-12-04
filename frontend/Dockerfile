# Stage 1: Build
FROM node:20 AS build

WORKDIR /app

# Argumentos de build para configurar o frontend
ARG VITE_API_URL=/api
ARG VITE_PROJECT_NAME="App Boilerplate"
ENV VITE_API_URL=$VITE_API_URL
ENV VITE_PROJECT_NAME=$VITE_PROJECT_NAME

COPY package*.json ./
RUN npm install --legacy-peer-deps

COPY . .
RUN npm run build

# Stage 2: Serve
FROM nginx:alpine

# Copia os arquivos buildados do Stage 1
COPY --from=build /app/dist /usr/share/nginx/html

# Configuração para SPA (redirecionar rotas para index.html)
RUN echo 'server { \
    listen 80; \
    location / { \
        root /usr/share/nginx/html; \
        index index.html index.htm; \
        try_files $uri $uri/ /index.html; \
    } \
}' > /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
