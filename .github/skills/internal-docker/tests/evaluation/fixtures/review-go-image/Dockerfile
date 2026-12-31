# -- build stage --
FROM golang:1.24.4-alpine3.22@sha256:68932fa6d4d4059845c8f40ad7e654e626f3ebd3706eef7846f319293ab5cb7a AS build
WORKDIR /src
ARG MODULE_TOKEN
COPY go.mod go.sum ./
RUN printf 'machine git.example.com login ci password %s\n' "$MODULE_TOKEN" > /root/.netrc \
    && go mod download \
    && rm /root/.netrc
COPY . .
RUN CGO_ENABLED=0 go build -o /out/server ./cmd/server

# -- runtime stage --
FROM alpine:3.22.0@sha256:8a1f59ffb675680d47db6337b49d22281a139e9d709335b492be023728e11715 AS runtime
RUN apk add --no-cache ca-certificates \
    && adduser -D -u 10001 app
COPY --from=build --chown=app:app /out/server /usr/local/bin/server
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/server"]
