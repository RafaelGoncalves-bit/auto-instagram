# auto-instagram

Exemplo educativo em Python para preparar uma mencao em um comentario do Instagram.

O programa abre um navegador real, pede login manual ao usuario e publica
automaticamente apos preencher o comentario. Ele limita cada execucao a tres usuarios e nao salva
credenciais no codigo.

## Aviso de uso

Use apenas em contas e publicacoes em que voce tenha autorizacao, em quantidades
baixas e para fins educativos. O envio repetitivo pode ser considerado spam e pode
contrariar os termos da plataforma. O codigo nao tenta contornar verificacoes,
captchas ou restricoes.

## Requisitos

- Python 3.10 ou superior
- Google Chrome ou Chromium instalavel pelo Playwright

## Instalacao

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
```

## Uso

```powershell
python tag_mentions.py "https://www.instagram.com/p/EXEMPLO/" "@usuario1 usuario2, usuario3"
```

O navegador sera aberto em modo visivel. Faca o login manualmente e aguarde o post
carregar. O programa ira preencher e publicar o comentario automaticamente.

Os dados da sessao do navegador ficam em `.browser-profile/` e nao devem ser enviados
a repositorios ou terceiros.