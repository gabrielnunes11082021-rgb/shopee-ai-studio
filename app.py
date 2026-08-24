
import streamlit as st
from pathlib import Path
import json, re, time, tempfile

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"; DATA.mkdir(exist_ok=True)
UPLOADS=Path(tempfile.gettempdir())/"shopee_ai_studio_uploads"; UPLOADS.mkdir(exist_ok=True)
OUT=Path(tempfile.gettempdir())/"shopee_ai_studio_output"; OUT.mkdir(exist_ok=True)

st.set_page_config(page_title="Shopee AI Studio", page_icon="🤖", layout="wide")

# ---------- CSS ----------
st.markdown("""
<style>
.stApp {background:#f6f7fb;}
.block-container {max-width:1250px;padding-top:1.2rem;padding-left:1rem;padding-right:1rem;}
.hero {background:linear-gradient(135deg,#111827,#312e81);padding:28px;border-radius:24px;color:white;margin-bottom:20px;}
.hero h1 {font-size:36px;margin:0 0 5px;}
.hero p {opacity:.82;margin:0;}
.card {background:white;padding:20px;border-radius:18px;border:1px solid #e7e8ef;margin-bottom:14px;}
.metric {font-size:28px;font-weight:800;}
.status {padding:6px 10px;border-radius:999px;background:#e8f7ee;color:#16733a;display:inline-block;font-size:13px;font-weight:700;}
.small {color:#6b7280;font-size:13px;}
@media (max-width: 768px) {
  .block-container {padding: .75rem .65rem 2rem .65rem;}
  .hero {padding: 20px 16px;border-radius: 18px;}
  .hero h1 {font-size: 26px;}
  [data-testid="stHorizontalBlock"] {gap: .55rem;}
  [data-testid="stMetricValue"] {font-size: 1.35rem;}
  .stButton > button, .stDownloadButton > button {min-height: 46px;width: 100%;}
  textarea, input {font-size: 16px !important;}
}
</style>
""", unsafe_allow_html=True)

def load_products():
    p=DATA/"products.json"
    if not p.exists(): return []
    try: return json.loads(p.read_text(encoding="utf-8"))
    except: return []

def save_products(products):
    (DATA/"products.json").write_text(json.dumps(products,ensure_ascii=False,indent=2),encoding="utf-8")

products=load_products()

st.markdown("""
<div class="hero">
<h1>🤖 SHOPEE AI STUDIO</h1>
<p>Crie anúncios de produtos em vídeo, com narração e copy, em poucos cliques.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 📱 Menu")
    page=st.radio("Navegação",["🏠 Dashboard","➕ Novo Produto","🎬 Vídeos","🛒 Shopee","📊 Histórico","⚙️ Configurações"])
    st.divider()
    st.markdown("**Status da automação**")
    st.markdown('<span class="status">● Sistema online</span>',unsafe_allow_html=True)

# Dashboard
if page=="🏠 Dashboard":
    c1,c2,c3,c4=st.columns(4)
    c1.markdown('<div class="card"><div class="small">Produtos</div><div class="metric">%d</div></div>'%len(products),unsafe_allow_html=True)
    c2.markdown('<div class="card"><div class="small">Vídeos</div><div class="metric">%d</div></div>'%sum(1 for p in products if p.get("video")),unsafe_allow_html=True)
    c3.markdown('<div class="card"><div class="small">Publicados</div><div class="metric">%d</div></div>'%sum(1 for p in products if p.get("status")=="Publicado"),unsafe_allow_html=True)
    c4.markdown('<div class="card"><div class="small">Pendentes</div><div class="metric">%d</div></div>'%sum(1 for p in products if p.get("status")!="Publicado"),unsafe_allow_html=True)

    st.markdown("### ⚡ Fluxo automático")
    st.info("📸 Fotos → 🧠 Análise → ✍️ Copy → 🎙️ Narração → 🎬 Vídeo → #️⃣ Hashtags → 🛒 Shopee")
    st.caption("☁️ Esta versão é preparada para cloud. Para persistência definitiva de produtos e vídeos, conecte um banco/armazenamento externo.")

    st.markdown("### Produtos recentes")
    if not products:
        st.markdown('<div class="card"><b>Nenhum produto ainda.</b><br><span class="small">Clique em “Novo Produto” para começar.</span></div>',unsafe_allow_html=True)
    else:
        for p in products[-6:][::-1]:
            col1,col2,col3=st.columns([4,2,1])
            col1.markdown(f"**{p['nome']}**  \n`SKU: {p['sku']}`")
            col2.write("🟢 "+p.get("status","Pendente"))
            if p.get("video") and Path(p["video"]).exists():
                with col3:
                    st.download_button("🎬",Path(p["video"]).read_bytes(),file_name=Path(p["video"]).name,key="d"+p["sku"])

# New product
elif page=="➕ Novo Produto":
    st.markdown("## ➕ Novo Produto")
    st.caption("📱 Otimizado para celular • Envie os dados e as fotos. O painel organiza tudo por SKU.")

    col1,col2=st.columns(2)
    with col1:
        sku=st.text_input("Código / SKU",placeholder="KIAN-5L-900W")
        name=st.text_input("Nome do produto",placeholder="Panela de Pressão Elétrica Kian 5 Litros")
        url=st.text_input("🔗 Link do produto",placeholder="https://...")
        price=st.text_input("💰 Preço",placeholder="R$ 299,90")
    with col2:
        benefits=st.text_area("📝 Benefícios / características","900W\n5 litros\n14 funções\nProgramação automática",height=150)
        photos=st.file_uploader("📸 Fotos do produto",type=["jpg","jpeg","png","webp"],accept_multiple_files=True)

    st.markdown("### 🎯 Estilo do anúncio")
    style=st.selectbox("Tom",["Venda agressiva","Venda suave","Premium","TikTok viral"])
    cta=st.text_input("CTA","Compre agora na Shopee")

    if st.button("🚀 GERAR ANÚNCIO COMPLETO",type="primary",use_container_width=True):
        if not sku or not name or not photos:
            st.error("Preencha SKU, nome e envie pelo menos uma foto.")
        else:
            folder=UPLOADS/re.sub(r"[^A-Za-z0-9_-]","_",sku); folder.mkdir(exist_ok=True)
            photo_paths=[]
            for i,f in enumerate(photos):
                path=folder/f"{i:02d}_{f.name}"
                path.write_bytes(f.getbuffer()); photo_paths.append(str(path))

            b=[x.strip() for x in benefits.splitlines() if x.strip()]
            roteiro=[
                f"Você ainda faz isso do jeito difícil? Conheça {name}.",
                b[0] if b else "Mais praticidade para sua rotina.",
                b[1] if len(b)>1 else "Fácil de usar e pensado para o dia a dia.",
                b[2] if len(b)>2 else "Uma escolha inteligente para sua casa.",
                cta+"!"
            ]
            titulo=f"{name} | Oferta e praticidade"[:120]
            descricao=f"{name} foi pensado para facilitar sua rotina. "+" ".join(b[:5])+f" Confira a oferta e {cta.lower()}."
            hashtags="#Shopee #ShopeeBrasil #Oferta #AchadinhosShopee #ProdutoViral #Promocao #CasaPratica #ComprasOnline"
            record={"sku":sku,"nome":name,"url":url,"preco":price,"beneficios":b,"estilo":style,"cta":cta,
                    "roteiro":roteiro,"titulo":titulo,"descricao":descricao,"hashtags":hashtags,
                    "fotos":photo_paths,"status":"Vídeo pendente","video":""}
            products=[x for x in products if x["sku"]!=sku]; products.append(record); save_products(products)

            st.success("Produto cadastrado. O próximo passo é gerar o vídeo.")
            st.session_state["last_sku"]=sku

            st.markdown("### 🧠 Conteúdo gerado")
            st.write("**Título:**",titulo)
            st.write("**Descrição:**",descricao)
            st.write("**Hashtags:**",hashtags)
            st.write("**Roteiro:**")
            for x in roteiro: st.write("•",x)

            # Se o vídeo enviado anteriormente existir, permite anexá-lo ao produto.
            uploaded_video=st.file_uploader("🎬 Se você já possui o vídeo, envie aqui",type=["mp4","mov"],key="manual_video")
            if uploaded_video:
                vp=OUT/f"{sku}_FINAL.mp4"; vp.write_bytes(uploaded_video.getbuffer())
                for x in products:
                    if x["sku"]==sku: x["video"]=str(vp); x["status"]="Vídeo pronto"
                save_products(products)
                st.video(str(vp))
                st.success("Vídeo vinculado ao produto.")

# Videos
elif page=="🎬 Vídeos":
    st.markdown("## 🎬 Central de Vídeos")
    for p in products[::-1]:
        st.markdown(f"### {p['nome']}  ·  `{p['sku']}`")
        if p.get("video") and Path(p["video"]).exists():
            st.video(p["video"])
            st.download_button("⬇️ Baixar MP4",Path(p["video"]).read_bytes(),file_name=Path(p["video"]).name,key="v"+p["sku"])
        else:
            st.warning("Vídeo ainda não vinculado.")
        st.divider()

# Shopee
elif page=="🛒 Shopee":
    st.markdown("## 🛒 Seller Center")
    st.info("A conexão segura deve usar as credenciais/autorização disponíveis para sua conta. O painel não tenta contornar CAPTCHA ou 2FA.")
    st.markdown("### Status")
    st.markdown('<span class="status">● Preparado para integração</span>',unsafe_allow_html=True)
    st.markdown("### Produtos prontos")
    for p in products:
        st.markdown(f"**{p['nome']}** — `{p['sku']}` — {p.get('status','Pendente')}")
        cols=st.columns(3)
        with cols[0]:
            if p.get("video") and Path(p["video"]).exists():
                st.download_button("🎬 Vídeo",Path(p["video"]).read_bytes(),file_name=Path(p["video"]).name,key="sv"+p["sku"])
        with cols[1]: st.button("📋 Copiar dados",key="cp"+p["sku"])
        with cols[2]:
            if st.button("🚀 Preparar publicação",key="pub"+p["sku"]):
                st.success("Dados preparados. A confirmação final/publicação depende da integração disponível.")

# History
elif page=="📊 Histórico":
    st.markdown("## 📊 Histórico")
    if not products: st.info("Nenhum registro.")
    for p in products[::-1]:
        with st.expander(f"{p['nome']} — {p['sku']}"):
            st.write("Status:",p.get("status"))
            st.write("Título:",p.get("titulo"))
            st.write("Descrição:",p.get("descricao"))
            st.write("Hashtags:",p.get("hashtags"))
            st.write("Link:",p.get("url"))

# Settings
else:
    st.markdown("## ⚙️ Configurações")
    st.checkbox("Gerar narração automaticamente",value=True)
    st.checkbox("Gerar hashtags automaticamente",value=True)
    st.checkbox("Preparar publicação no Seller Center",value=True)
    st.selectbox("Formato de vídeo",["9:16 — TikTok/Reels/Shopee"])
    st.info("A publicação automática deve ser conectada somente por métodos autorizados pela Shopee.")
