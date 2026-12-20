FROM python:3.14-slim
WORKDIR /app
COPY structures.py build_lessons.py ./
COPY index.html public/
RUN python build_lessons.py
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "http.server", "8000", "--directory", "public"]
