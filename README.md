# example-app

Minimalna aplikacja testowa "example" (Python/Flask na obrazie UBI9), wykorzystywana jako wspólny obraz w wielu testach z kategorii `runbook/funkcjonalne/` (deployment, skalowanie, route, storage, rolling update, rollback, HPA) oraz w `runbook/bezpieczenstwo/` (skan podatności CVE, izolacja sieciowa).

## Endpointy

| Endpoint | Opis |
|---|---|
| `GET /` | Strona startowa HTML — wyświetla nazwę aplikacji, wersję (`APP_VERSION`) i nazwę poda (hostname). Używana do potwierdzenia dostępności aplikacji (np. przez `curl`) oraz do wizualnej weryfikacji rolling update/rollback. |
| `GET /healthz` | Zwraca `ok` — wykorzystywane jako `readinessProbe`/`livenessProbe`. |
| `GET /load?duration=<sekundy>` | Generuje sztuczne obciążenie CPU (busy-loop) przez podaną liczbę sekund (domyślnie 10) — do testu HPA (`funkcjonalne/test-027`). |

## Budowa obrazu

Wymagany `podman` (lub `docker`). Plik budowy obrazu to `Containerfile` (konwencja podman) — `podman build` znajduje go automaticznie bez potrzeby flagi `-f`.

Obrazy są budowane z jawnym tagiem odpowiadającym wersji aplikacji (`APP_VERSION`) — nigdy z tagiem `latest`, żeby jednoznacznie rozróżniać wersje w testach rolling update/rollback.

Jeśli budujesz na architekturze innej niż x86_64 (np. Apple Silicon/M1), a klaster docelowy korzysta z węzłów x86_64, dodaj `--platform linux/amd64`:

```bash
cd resources/example-app

# wersja 1 (użyta w większości testów)
podman build --platform linux/amd64 -t quay.io/pbartczak/ocp-test/example:v1 --build-arg APP_VERSION=v1 .

# wersja 2 (potrzebna wyłącznie do testu rolling update / rollback)
podman build --platform linux/amd64 -t quay.io/pbartczak/ocp-test/example:v2 --build-arg APP_VERSION=v2 .
```

## Test lokalny (opcjonalnie, przed publikacją)

```bash
podman run --rm -p 8080:8080 quay.io/pbartczak/ocp-test/example:v1
curl -s localhost:8080/
curl -s localhost:8080/healthz
```

## Publikacja do registry

Obraz jest publikowany na `quay.io/pbartczak/ocp-test/example` (repozytorium publiczne — klaster może pobrać obraz bez `imagePullSecret`). Wymaga wcześniejszego `podman login quay.io`.

```bash
podman push quay.io/pbartczak/ocp-test/example:v1
podman push quay.io/pbartczak/ocp-test/example:v2
```

## Manifesty Kubernetes/OpenShift

Manifesty `Deployment`/`Service` nie są przechowywane osobno w tym katalogu — każdy test, który ich potrzebuje, ma je wklejone bezpośrednio w swoich krokach (np. [funkcjonalne/test-015](../../runbook/funkcjonalne/test-015-deployment-aplikacji-example.md), [bezpieczenstwo/test-014](../../runbook/bezpieczenstwo/test-014-network-policy-izolacja.md)) w formie gotowej do skopiowania (`cat << EOF | oc create -f -`), żeby dany test był samowystarczalny. Dla testu rolling update ([test-028](../../runbook/funkcjonalne/test-028-rolling-update.md)) obraz jest podmieniany na tag `v2` poleceniem `oc set image`, bez potrzeby ponownego tworzenia zasobów.

Jeśli klaster docelowy używa certyfikatu self-signed, dodaj `--insecure-skip-tls-verify=true` do `oc login`.

## Testy wykorzystujące ten obraz

- `funkcjonalne/test-015` — deployment aplikacji
- `funkcjonalne/test-016` — skalowanie do 3 replik
- `funkcjonalne/test-017` — route i dostęp z zewnątrz
- `funkcjonalne/test-018` — PVC (utworzenie, zapis plików, weryfikacja persystencji)
- `funkcjonalne/test-019` — auto-restart poda
- `funkcjonalne/test-020`, `test-021` — exec i logi
- `funkcjonalne/test-026` — build S2I z kodu źródłowego (ten sam `app.py`/`requirements.txt`)
- `funkcjonalne/test-027` — HPA (endpoint `/load`)
- `funkcjonalne/test-028` — rolling update (`v1` → `v2`)
- `funkcjonalne/test-029` — rollback
- `funkcjonalne/test-030` — ConfigMap/Secret
- `funkcjonalne/test-036` — usunięcie projektu (cleanup, ostatni test w kategorii)
- `bezpieczenstwo/test-013` — skan podatności CVE (ACS/roxctl)
- `bezpieczenstwo/test-014` — izolacja sieciowa (NetworkPolicy) — przeniesiony z pierwotnej numeracji funkcjonalnej (Krok 12)
