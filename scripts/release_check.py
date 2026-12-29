import argparse
import json
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


def inspect_release(base_url: str, expected_version: str) -> list[str]:
    parsed = urlsplit(base_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in {"", "/"}:
        raise ValueError("Нужен адрес корня HTTP/HTTPS без секретов и параметров")
    base_url = base_url.rstrip("/")
    results = []
    for path, expected, label in [("/", 200, "version"), ("/health", 200, "process"), ("/docs", 200, "docs"), ("/tasks", 401, "anonymous_access")]:
        request = Request(base_url + path, method="GET")
        try:
            with urlopen(request, timeout=5) as response:
                status, body, headers = response.status, response.read(), response.headers
        except HTTPError as exc:
            status, body, headers = exc.code, exc.read(), exc.headers
        except (URLError, TimeoutError, OSError):
            raise ValueError("Нет доступного ответа: " + label) from None
        if status != expected:
            raise ValueError("Неожиданный HTTP-статус: " + label)
        if path in {"/", "/health"}:
            try:
                payload = json.loads(body)
            except (ValueError, UnicodeError):
                raise ValueError("Ожидался JSON: " + label) from None
            if not isinstance(payload, dict):
                raise ValueError("Ожидался объект: " + label)
            if path == "/" and (payload.get("service") != "CloudTasks" or payload.get("version") != expected_version):
                raise ValueError("Версия не совпадает")
            if path == "/health" and payload.get("status") != "ok":
                raise ValueError("Процесс не подтвердил состояние")
        if path == "/tasks" and headers.get("WWW-Authenticate", "").lower() != "bearer":
            raise ValueError("Нет ожидаемого Bearer-запроса")
        results.append(label)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--expected-version", required=True)
    args = parser.parse_args()
    try:
        checks = inspect_release(args.base_url, args.expected_version)
    except ValueError as exc:
        print(json.dumps({"passed": False, "reason": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps({"passed": True, "checks": checks}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
