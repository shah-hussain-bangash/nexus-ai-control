# Isolated Linux parser container

The opt-in `container` extraction backend adds a deployment boundary around
native document parsing. The existing `process` backend remains the default
for local compatibility. A separately configured [required malware gate](REQUIRED_MALWARE_SCAN.md) can
scan before either parser backend. Parser isolation alone does not enable scanning.

## Build and select

On an operator-managed Linux host with a local Docker daemon, from the repository root:

```sh
docker build -t nexus-extractor-reviewed -f infra/extractor/Dockerfile .
docker image inspect --format='{{.Id}}' nexus-extractor-reviewed
```

Review the image and record its exact `sha256:...` image ID. Configure the
separately supervised ingestion worker with:

```text
NEXUS_INGESTION_EXTRACTION_BACKEND=container
NEXUS_INGESTION_CONTAINER_IMAGE=sha256:<the-64-hex-local-image-id>
NEXUS_INGESTION_CONTAINER_SOCKET=/var/run/docker.sock
NEXUS_INGESTION_IN_ACTION_WORKER=0
```

Restart the API and dedicated ingestion worker with the same selected settings.
Continue using the existing ingestion worker command. Selecting a backend does
not start a worker, build/pull an image or create a monitoring service.

The host needs permission to use that local Unix socket. The parent worker and
daemon are trusted infrastructure; daemon access is powerful. Do not mount the
daemon socket into the parser or expose it to uploaded content. A rootless
daemon may use its explicit local socket path. Remote Docker endpoints and
automatic image pulls are unsupported. Windows keeps the process backend;
selecting container extraction there fails closed.

## Enforced runtime request

Each invocation uses a generated container name and the exact installed image
ID, with no network interface except loopback, non-root UID/GID 65532, a
read-only root, all capabilities dropped and no-new-privileges. Limits request
1 CPU, 1 GiB memory with no additional swap, 32 PIDs and 16 MiB temporary mounts.
The daemon must support/enforce these Linux controls. Default daemon seccomp and
host security controls remain enabled; the launcher never requests privileged
mode or an unconfined profile.

Only the uploaded file and a bounded parser configuration are mounted read-only.
The application, database, source checkout, credentials, Docker socket and host
output directory are not mounted. The image contains only parser modules,
Pillow/PDFium and English/Arabic Tesseract packages. Application environment
variables and proxy/cloud credentials are not passed into the container.

The container supervises the parser's wall time. The parent separately bounds
its wait, reads at most 128 KiB from the result pipe and requests forced cleanup
on timeout or failure. Known cleanup failures discard success. Daemon or host
failure still needs operator supervision; this does not prove cleanup under a
host crash or a compromised daemon. Native process limits remain in the child.
The original source stays in existing intake retention until publication,
cancellation, expiry or archival according to the existing flow.

Container failure never falls back to host parsing. Existing lease, author
permission, cancellation and explicit publication-review checks remain active.
Capabilities expose the configured backend and host support without claiming
that the daemon/image/language data has been accepted.

## Verification

The dedicated workflow runs the existing extraction/publication regressions on
Linux and Windows. Its Linux container job builds the actual image, extracts
synthetic TXT/DOCX/PDF files, verifies review-before-publication, probes the
effective user/network/mount/cgroup restrictions, and tests timeout removal with
a deliberately stalled disposable test image.

The base image and OS packages still require normal dependency/image scanning,
review, rebuilding and deployment approval. CI is not target deployment
acceptance. This closes the implemented container-boundary gap for an explicitly
selected Linux reference deployment; production scanner/signature-feed acceptance, source synchronization,
representative bilingual quality and target security review remain separate work.

Docker flag reference: https://docs.docker.com/reference/cli/docker/container/run/
