import requests
from bs4 import BeautifulSoup

print("Demo: Hello World!\n")
print("Buscando informações de teste...")

# URL de exemplo (site padrão para testes na web)
url = "https://example.com"

try:
    # 1. Usando o 'requests' para baixar a página
    response = requests.get(url)
    response.raise_for_status()  # Garante que não houve erro na requisição

    # 2. Usando o 'BeautifulSoup' para ler o HTML
    soup = BeautifulSoup(response.text, "html.parser")

    # 3. Extraindo a tag <title> de forma segura
    page_title = soup.title.string if soup.title else "Título não encontrado"

    print(f"Título encontrado: '{page_title}'")
    print("Sucesso! As bibliotecas 'requests' e 'bs4' estão funcionando perfeitamente.")

except Exception as e:
    print(f"Ocorreu um erro ao testar as bibliotecas: {e}")
