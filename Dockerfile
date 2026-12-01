FROM golang:1.25.1-alpine AS builder
WORKDIR /app
RUN go mod download github.com/aliskhannn/asma-ul-husna-bot@v1.0.1 && cp -R "$(go env GOMODCACHE)/github.com/aliskhannn/asma-ul-husna-bot@v1.0.1/." /app/ && chmod -R u+w /app
RUN go mod download && go mod verify && CGO_ENABLED=0 go build -trimpath -o /out/husna-bot ./cmd/bot
RUN CGO_ENABLED=0 go install github.com/pressly/goose/v3/cmd/goose@v3.24.2
FROM alpine:3.22
RUN apk add --no-cache ca-certificates tzdata && addgroup -S bot && adduser -S -G bot bot
WORKDIR /app
COPY --from=builder /out/husna-bot .
COPY --from=builder /go/bin/goose /usr/local/bin/goose
COPY --from=builder /app/config ./config
COPY --from=builder /app/assets ./assets
COPY --from=builder /app/migrations ./migrations
COPY --from=builder /app/LICENSE ./LICENSE
COPY entrypoint.sh .
USER bot
ENTRYPOINT ["/bin/sh","/app/entrypoint.sh"]
