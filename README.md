# Carteirinhas ARTIFIOS — cadastro de artesãos com carteirinha automática

Aplicação em Streamlit que cadastra artesãos, gera a carteirinha com foto e
QR Code e grava tudo no Airtable. O QR Code aponta para a verificação da
carteirinha, então a validação não depende de conferir papel.

## Funcionalidades

- Formulário completo de cadastro de artesãos
- Geração automática da carteirinha com foto e QR Code
- Verificação da carteirinha via QR Code
- Download da carteirinha em JPG
- Persistência no Airtable
- Modo desenvolvimento — roda sem Airtable configurado

## Rodando

Requer Python 3.11+.

```bash
uv sync            # ou: pip install -e .
cp .env.example .env
streamlit run streamlit_app.py
```

Variáveis necessárias (veja `.env.example`):

| Variável | Descrição |
|---|---|
| `AIRTABLE_API_KEY` | Token de acesso pessoal do Airtable |
| `AIRTABLE_BASE_ID` | ID da base (`app...`) |
| `AIRTABLE_TABLE_NAME` | Nome da tabela de artesãos |

Sem essas variáveis a aplicação sobe em modo desenvolvimento, com dados locais
e sem gravar no Airtable.

## Estrutura

| Arquivo | Responsabilidade |
|---|---|
| `streamlit_app.py` | Interface, formulário e fluxo de cadastro |
| `airtable_helper.py` | Leitura e escrita no Airtable |
| `utils.py` | Geração da carteirinha, QR Code e tratamento de imagem |
| `assets/` | Recursos visuais da carteirinha |

---

**Gabriel Chaves** · [gabchaves2@gmail.com](mailto:gabchaves2@gmail.com)
