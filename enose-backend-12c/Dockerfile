FROM rust:bookworm AS builder
WORKDIR /app
COPY Cargo.toml ./
COPY src ./src
COPY dashboard.html ./dashboard.html
COPY dashboard_new.html ./dashboard_new.html
RUN cargo build --release --bin enose-cloud

FROM debian:bookworm-slim
RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=builder /app/target/release/enose-cloud /app/enose-cloud
COPY --from=builder /app/dashboard.html /app/dashboard.html
COPY --from=builder /app/dashboard_new.html /app/dashboard_new.html
ENV HOST=0.0.0.0
ENV PORT=8080
EXPOSE 8080
CMD ["/app/enose-cloud"]
