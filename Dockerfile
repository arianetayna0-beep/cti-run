FROM maven:3.9.9-eclipse-temurin-21 AS build

WORKDIR /build
COPY backend/pom.xml backend/pom.xml
COPY backend/src backend/src
RUN mvn -f backend/pom.xml -DskipTests package

FROM eclipse-temurin:21-jre-jammy

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv python3-pip \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/cti-venv

ENV PATH="/opt/cti-venv/bin:${PATH}"
WORKDIR /app

COPY analytics-python/requirements.txt analytics-python/requirements.txt
RUN pip install --no-cache-dir -r analytics-python/requirements.txt

COPY analytics-python analytics-python
COPY --from=build /build/backend/target/*.jar app.jar

ENV PYTHON=/opt/cti-venv/bin/python
ENV ANALYTICS_SCRIPT=/app/analytics-python/cti_insights.py
ENV ANALYTICS_OUTPUT=/tmp/cti-relatorios

EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
