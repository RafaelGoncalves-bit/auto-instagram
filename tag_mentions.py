import argparse
import random
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

MAX_MENTIONS = 1000

COOLDOWN_MIN = 30
COOLDOWN_MAX = 90

PROFILE_DIR = Path(__file__).resolve().parent / ".browser-profile"


def parse_usernames(value: str) -> list[str]:
    usernames = []

    for item in value.replace(",", " ").split():
        username = item.strip().lstrip("@")

        if re.fullmatch(r"[A-Za-z0-9._]{1,30}", username):
            if username not in usernames:
                usernames.append(username)
        else:
            raise ValueError(f"Nome de usuario invalido: {item}")

    if not usernames:
        raise ValueError("Informe ao menos um nome de usuario.")

    if len(usernames) > MAX_MENTIONS:
        raise ValueError(f"O limite deste exemplo e de {MAX_MENTIONS} mencoes.")

    return usernames


def find_comment_box(page):
    selectors = [
        'textarea[aria-label*="coment" i]',
        'textarea[aria-label*="comment" i]',
        'textarea[placeholder*="coment" i]',
        'textarea[placeholder*="comment" i]',
        '[contenteditable="true"][role="textbox"][aria-label*="coment" i]',
        '[contenteditable="true"][role="textbox"][aria-label*="comment" i]',
    ]

    for selector in selectors:
        locator = page.locator(selector).first

        if locator.count():
            return locator

    return page.locator(
        "textarea[aria-label], textarea[placeholder], "
        '[contenteditable="true"][role="textbox"]'
    ).first


def find_publish_button(page):
    for name in ("Publicar", "Postar", "Post"):
        locator = page.get_by_role("button", name=name, exact=True).first

        if locator.count():
            return locator

    raise RuntimeError("Nao encontrei o botao Publicar/Postar.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Publica mencoes individuais no Instagram."
    )

    parser.add_argument("post_url", help="URL de um post/reel publico")

    parser.add_argument("usernames", help="Usuarios separados por espaco ou virgula")

    args = parser.parse_args()

    if not re.match(
        r"https://(www\.)?instagram\.com/(p|reel|reels)/[^/?]+", args.post_url
    ):
        parser.error("Informe uma URL valida do Instagram.")

    try:
        usernames = parse_usernames(args.usernames)

    except ValueError as exc:
        parser.error(str(exc))

    PROFILE_DIR.mkdir(exist_ok=True)

    with sync_playwright() as playwright:

        context = playwright.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            headless=False,
            viewport={"width": 1280, "height": 820},
        )

        try:
            page = context.pages[0] if context.pages else context.new_page()

            page.goto("https://www.instagram.com/", wait_until="domcontentloaded")

            input("Conclua o login e pressione ENTER para iniciar...")

            print(f"\nAbrindo publicacao: {args.post_url}")

            page.goto(args.post_url, wait_until="domcontentloaded")

            page.wait_for_timeout(2500)

            total = len(usernames)
            enviados = 0

            print(f"\nTotal de comentarios: {total}")
            print("=" * 50)

            for index, username in enumerate(usernames, start=1):

                comment = f"@{username}"

                print(f"\n[{index}/{total}] Preparando {comment}")

                try:
                    comment_box = find_comment_box(page)

                    comment_box.wait_for(state="visible", timeout=15000)

                    comment_box.click()
                    comment_box.fill(comment)

                    publish_button = find_publish_button(page)

                    publish_button.wait_for(state="visible", timeout=10000)

                    publish_button.click(timeout=10000)

                    enviados += 1

                    print(f"Envio solicitado: {comment}")

                    if index < total:

                        cooldown = random.randint(COOLDOWN_MIN, COOLDOWN_MAX)

                        print(f"Cooldown sorteado: {cooldown} segundos.")

                        time.sleep(cooldown)

                except (PlaywrightTimeoutError, RuntimeError) as exc:

                    print(f"Erro ao publicar {comment}: {exc}", file=sys.stderr)

                    print("Processo interrompido.")

                    return 1

            print("\n" + "=" * 50)
            print("PROCESSO FINALIZADO")
            print(f"Envios solicitados: {enviados}/{total}")
            print("=" * 50)

            return 0

        finally:
            context.close()


if __name__ == "__main__":
    raise SystemExit(main())
