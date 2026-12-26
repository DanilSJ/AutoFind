import pathlib


def load_cookies(file_path: pathlib.Path) -> dict[str, str]:
    cookies = {}

    with file_path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            if line.startswith("#HttpOnly_"):
                line = line[len("#HttpOnly_"):]
            elif line.startswith("#"):
                continue

            parts = line.split("\t")

            if len(parts) == 7:
                name = parts[5]
                value = parts[6]
                cookies[name] = value

    return cookies
