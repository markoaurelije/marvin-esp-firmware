# KiCad 9 toolchain for the carrier generator. Build and use it through build.sh.
FROM eclipse-temurin:21-jre AS jre

FROM kicad/kicad:9.0.9-full
USER root
RUN apt-get update && apt-get install -y --no-install-recommends python3-cairosvg zip fontconfig && rm -rf /var/lib/apt/lists/*
COPY --from=jre /opt/java/openjdk /opt/java/openjdk
ADD --chmod=644 https://github.com/freerouting/freerouting/releases/download/v2.1.0/freerouting-2.1.0.jar /opt/freerouting.jar
# the image has no user config: without the stock library tables ERC warns about every symbol
RUN mkdir -p /root/.config/kicad/9.0 && cp /usr/share/kicad/template/sym-lib-table /usr/share/kicad/template/fp-lib-table /root/.config/kicad/9.0/
ENV HOME=/root
ENV PATH="/opt/java/openjdk/bin:${PATH}" PYTHONDONTWRITEBYTECODE=1
WORKDIR /w
