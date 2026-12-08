FROM python:3.11-slim

WORKDIR /tests

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY test_app.py .

RUN mkdir -p /reports

ENV APP_URL=http://todo-app:3000
ENV SELENIUM_URL=http://selenium-chrome:4444/wd/hub
ENV REPORT_DIR=/reports

CMD ["python", "test_app.py"]
