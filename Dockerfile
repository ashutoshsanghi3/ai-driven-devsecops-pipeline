FROM eclipse-temurin:8-jre-alpine

# Set the working directory
WORKDIR /app

# Create a secure, non-root system group and user
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Copy the built jar file into the image and grant ownership to the non-root user
# Note: The jar file will be generated in the target directory by the Maven build
COPY --chown=appuser:appgroup target/spring-boot-2-hello-world-1.0.2-SNAPSHOT.jar app.jar

# Switch execution context from root to the secure user
USER appuser

# Expose the application port
EXPOSE 8080

# Run the jar file securely under the appuser context
ENTRYPOINT ["java", "-jar", "app.jar"]