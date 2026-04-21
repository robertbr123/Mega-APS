# Multi-stage: build + nginx
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --no-fund --no-audit
COPY . .
RUN npm run build || npx vite build

FROM nginx:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
# Copiado como template para que o entrypoint do nginx substitua as variáveis de ambiente
COPY nginx.conf /etc/nginx/templates/default.conf.template
# Limita o envsubst apenas à variável customizada, preservando variáveis nativas do nginx ($host, $uri, etc.)
ENV NGINX_ENVSUBST_VARS=ADMINISTRADOR_API_URL
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
