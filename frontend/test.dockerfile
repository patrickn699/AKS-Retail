# FROM node:24-bookworm as build
# WORKDIR /home/node/app
# COPY --chown=node:node package*.json ./
# RUN chown -R node:node /home/node
# USER node
# RUN npm install
# COPY --chown=node:node . .
# RUN npm run build

# # FROM nginx:1.25.2-alpine as production
# # RUN addgroup -S nginxgroup && adduser -S appuser -G nginxgroup
# # COPY --from=build /home/node/app/dist /usr/share/nginx/html
# # COPY --chown=appuser:nginxgroup nginx.conf /etc/nginx/conf.d/default.conf
# # RUN chown -R appuser:nginxgroup \
# #     /usr/share/nginx/html \
# #     /var/cache/nginx \
# #     /var/log/nginx \
# #     /etc/nginx
# # USER appuser
# # EXPOSE 8080

# FROM nginxinc/nginx-unprivileged:stable-alpine

# COPY --from=build /home/node/app/dist /usr/share/nginx/html

# COPY nginx.conf /etc/nginx/conf.d/default.conf

# EXPOSE 8080


# Stage 1: Build React application
FROM node:24-bookworm AS build

WORKDIR /home/node/app

RUN chown -R node:node /home/node/app

USER node

COPY --chown=node:node package*.json ./

RUN npm install

COPY --chown=node:node . .

RUN npm run build


# Stage 2: Production Nginx
FROM nginxinc/nginx-unprivileged:stable-alpine AS production

COPY --from=build /home/node/app/dist /usr/share/nginx/html

COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 8080