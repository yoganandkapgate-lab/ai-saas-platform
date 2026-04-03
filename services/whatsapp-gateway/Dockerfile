FROM node:20-alpine

WORKDIR /app

COPY services/whatsapp-gateway/package*.json services/whatsapp-gateway/
RUN npm ci --only=production

COPY services/whatsapp-gateway/ services/whatsapp-gateway/

EXPOSE 4001

CMD ["node", "src/index.js"]