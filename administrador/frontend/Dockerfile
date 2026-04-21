# Multi-stage: build + nginx
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --no-fund --no-audit
COPY . .
RUN npm run build || npx vite build

FROM nginx:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
# Template com envsubst para substituir ADMINISTRADOR_API_URL
COPY nginx.conf /etc/nginx/templates/default.conf.template
# Valor default caso o Dokploy não injete a variável
ENV ADMINISTRADOR_API_URL=http://administrador-backend:8000
ENV NGINX_ENVSUBST_VARS=ADMINISTRADOR_API_URL
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
