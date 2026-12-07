# Site L’INSTANT + API (devis, contact, espace de gestion) sur un serveur Node, hors Netlify.
FROM node:22-slim
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npx eleventy
ENV LINSTANT_PRODUCTION=1 LINSTANT_STOCKAGE=fichiers LINSTANT_DOSSIER_DONNEES=/data PORT=8080
VOLUME /data
EXPOSE 8080
CMD ["node", "scripts/serveur-local.mjs"]
