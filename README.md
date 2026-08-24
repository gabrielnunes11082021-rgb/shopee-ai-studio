# Shopee AI Studio — Online / Mobile Ready

Painel Streamlit preparado para publicação em nuvem e uso pelo navegador do celular.

## Rodar localmente

```bash
pip install -r requirements.txt
streamlit run app/app.py
```

## Publicar no Streamlit Community Cloud

1. Envie esta pasta para um repositório GitHub.
2. Abra o Streamlit Community Cloud.
3. Crie um app apontando para `app/app.py`.
4. Use Python 3.12.
5. O `requirements.txt` já está incluído.

## Importante sobre armazenamento

A versão base usa arquivos locais para dados e vídeos. Em hospedagem gratuita, esse armazenamento pode ser temporário. Para produção real, conecte um banco de dados e armazenamento de objetos (por exemplo, Supabase/S3) e coloque as chaves em `st.secrets`.

## O que foi preparado

- Interface responsiva para celular.
- Menu lateral adaptado para telas pequenas.
- Upload múltiplo de imagens.
- Cadastro por SKU.
- Geração de título, descrição, hashtags e roteiro.
- Central de vídeos com download.
- Área de preparação para Shopee.
- Configuração de upload de até 200 MB.
- Configuração de tema e servidor para cloud.
- Segredos fora do código via `.streamlit/secrets.toml`.

A publicação automática na Shopee deve ser implementada somente por APIs/autorização permitidas pela plataforma; CAPTCHA e 2FA não são contornados.
