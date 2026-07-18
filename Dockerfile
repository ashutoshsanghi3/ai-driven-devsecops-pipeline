FROM openjdk:8-jre-alpine

# Set the working directory
WORKDIR /app

# Copy the built jar file into the image
# Note: The jar file will be generated in the target directory by the Maven build
COPY target/spring-boot-2-hello-world-1.0.2-SNAPSHOT.jar app.jar

# Expose the application port
EXPOSE 8080

# Run the jar file as root user (intentionally insecure)
ENTRYPOINT ["java", "-jar", "app.jar"]
