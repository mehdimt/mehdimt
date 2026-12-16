FROM python:3.12-slim
WORKDIR /app
COPY dashboard/ /app/dashboard/
RUN useradd --system --uid 10001 portfolio
USER 10001
EXPOSE 8000
CMD ["python","dashboard/server.py","--host","0.0.0.0","--results","/reports"]
