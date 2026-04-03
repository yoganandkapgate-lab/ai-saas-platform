FROM node:20-alpine

WORKDIR /app

COPY services/dashboard-api/package*.json services/dashboard-api/
RUN npm ci --only=production

COPY services/dashboard-api/ services/dashboard-api/

EXPOSE 4002

CMD ["node", "src/index.js"]