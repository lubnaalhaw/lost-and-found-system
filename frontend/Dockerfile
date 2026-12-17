# Official Nginx image (static web server)
FROM nginx:alpine

# Nginx configuration (serves pages + forwards /api to the backend)
COPY nginx/default.conf /etc/nginx/conf.d/default.conf

# The HTML pages
COPY *.html /usr/share/nginx/html/

EXPOSE 80
