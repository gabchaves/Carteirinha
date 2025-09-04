import streamlit as st
import os
from PIL import Image
import io
import base64
from airtable_helper import AirtableHelper
from utils import generate_id_card, generate_qr_code
import tempfile

# Page configuration
st.set_page_config(
    page_title="Sistema de Cadastro - Carteirinhas ARTIFIOS",
    page_icon="🎨",
    layout="wide"
)

# Initialize Airtable helper
@st.cache_resource
def get_airtable_helper():
    """Initialize Airtable helper with caching"""
    return AirtableHelper()

def main():
    st.title("🎨 Sistema de Cadastro - Carteirinhas ARTIFIOS")
    st.markdown("Sistema de cadastro para artesãos com geração automática de carteirinhas")
    
    # Check if we're in verification mode
    query_params = st.query_params
    if "verify" in query_params and "rec_id" in query_params:
        show_verification_page(query_params["rec_id"])
        return
    
    # Main registration form
    show_registration_form()

def show_registration_form():
    """Display the main registration form"""
    
    with st.form("registration_form"):
        st.subheader("📝 Dados do Artesão")
        
        # Personal information
        col1, col2 = st.columns(2)
        
        with col1:
            nome_completo = st.text_input("Nome Completo *", placeholder="Digite o nome completo")
            cpf = st.text_input("CPF *", placeholder="000.000.000-00")
            telefone = st.text_input("Telefone *", placeholder="(00) 00000-0000")
        
        with col2:
            bairro = st.text_input("Bairro *", placeholder="Digite o bairro")
            redes_sociais = st.text_input("Redes Sociais", placeholder="@instagram, facebook.com/perfil")
            numero_cadastro = st.text_input("Número de Cadastro ARTIFIOS/CLICKFIOS", placeholder="Digite o número de cadastro")
        
        # Artesanatos multiselect
        st.subheader("🧶 Tipos de Artesanato")
        artesanatos = st.multiselect(
            "Selecione os tipos de artesanato que você pratica:",
            options=["Crochê", "Tricô", "Amigurumi", "Costura Criativa", "Outros"],
            default=[]
        )
        
        # Photo upload
        st.subheader("📷 Foto para Carteirinha")
        uploaded_file = st.file_uploader(
            "Faça upload da sua foto (JPG ou PNG):",
            type=['jpg', 'jpeg', 'png'],
            help="A foto será redimensionada automaticamente para a carteirinha"
        )
        
        # Preview uploaded photo
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Foto carregada", width=200)
        
        # Form buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            preview_btn = st.form_submit_button("👁️ Gerar Pré-visualização", use_container_width=True)
        
        with col2:
            save_btn = st.form_submit_button("💾 Salvar no Airtable", use_container_width=True)
        
        with col3:
            download_btn = st.form_submit_button("⬇️ Baixar JPG", use_container_width=True)
    
    # Handle form submissions
    if preview_btn or save_btn or download_btn:
        # Validate required fields
        if not all([nome_completo, cpf, telefone, bairro]):
            st.error("❌ Por favor, preencha todos os campos obrigatórios marcados com *")
            return
        
        if uploaded_file is None:
            st.error("❌ Por favor, faça upload de uma foto")
            return
        
        # Prepare data
        form_data = {
            "nome_completo": nome_completo,
            "cpf": cpf,
            "telefone": telefone,
            "bairro": bairro,
            "redes_sociais": redes_sociais,
            "artesanatos": ", ".join(artesanatos),
            "numero_cadastro": numero_cadastro
        }
        
        try:
            # Generate ID card
            with st.spinner("Gerando carteirinha..."):
                photo_image = Image.open(uploaded_file)
                
                # Generate QR code (placeholder URL for preview)
                qr_code = generate_qr_code(f"https://app-url/verify?rec_id=placeholder")
                
                # Generate ID card
                card_image = generate_id_card(form_data, photo_image, qr_code)
            
            if preview_btn:
                st.success("✅ Pré-visualização gerada com sucesso!")
                st.subheader("🎴 Pré-visualização da Carteirinha")
                st.image(card_image, caption="Carteirinha gerada", width=600)
            
            elif save_btn:
                # Save to Airtable
                airtable = get_airtable_helper()
                
                if airtable.is_connected():
                    with st.spinner("Salvando no Airtable..."):
                        # Convert image to bytes for upload
                        img_byte_arr = io.BytesIO()
                        card_image.save(img_byte_arr, format='JPEG', quality=95)
                        img_byte_arr.seek(0)
                        
                        # Create record in Airtable
                        record_id = airtable.create_record(form_data, img_byte_arr.getvalue())
                        
                        if record_id:
                            st.success(f"✅ Cadastro salvo com sucesso! ID: {record_id}")
                            st.subheader("🎴 Carteirinha Gerada")
                            st.image(card_image, caption="Carteirinha salva no sistema", width=600)
                            
                            # Show verification link
                            verification_url = f"?verify=true&rec_id={record_id}"
                            st.info(f"🔍 Link de verificação: {verification_url}")
                        else:
                            st.error("❌ Erro ao salvar no Airtable. Tente novamente.")
                else:
                    st.warning("⚠️ Modo de desenvolvimento - Airtable não configurado")
                    st.subheader("🎴 Carteirinha Gerada (Modo Dev)")
                    st.image(card_image, caption="Carteirinha em modo desenvolvimento", width=600)
            
            elif download_btn:
                # Prepare download
                img_byte_arr = io.BytesIO()
                card_image.save(img_byte_arr, format='JPEG', quality=95)
                img_byte_arr.seek(0)
                
                st.download_button(
                    label="📥 Baixar Carteirinha",
                    data=img_byte_arr.getvalue(),
                    file_name=f"carteirinha_{nome_completo.replace(' ', '_')}.jpg",
                    mime="image/jpeg"
                )
                
                st.success("✅ Carteirinha pronta para download!")
                st.image(card_image, caption="Carteirinha para download", width=600)
                
        except Exception as e:
            st.error(f"❌ Erro ao processar: {str(e)}")

def show_verification_page(record_id):
    """Display verification page for a specific record"""
    st.subheader("🔍 Verificação de Carteirinha")
    
    airtable = get_airtable_helper()
    
    if not airtable.is_connected():
        st.error("❌ Sistema de verificação indisponível (Airtable não configurado)")
        return
    
    try:
        with st.spinner("Carregando dados..."):
            record = airtable.get_record(record_id)
        
        if record:
            fields = record.get('fields', {})
            
            # Display verification info
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write("**Nome:**", fields.get('nome_completo', 'N/A'))
                st.write("**CPF:**", fields.get('cpf', 'N/A'))
                st.write("**Telefone:**", fields.get('telefone', 'N/A'))
                st.write("**Bairro:**", fields.get('bairro', 'N/A'))
                st.write("**Artesanatos:**", fields.get('artesanatos', 'N/A'))
                if fields.get('numero_cadastro'):
                    st.write("**Número ARTIFIOS/CLICKFIOS:**", fields.get('numero_cadastro'))
            
            with col2:
                # Display card image if available
                attachments = fields.get('carteirinha_image', [])
                if attachments:
                    st.image(attachments[0]['url'], caption="Carteirinha", width=300)
            
            st.success("✅ Cadastro verificado com sucesso!")
            
        else:
            st.error("❌ Registro não encontrado")
            
    except Exception as e:
        st.error(f"❌ Erro na verificação: {str(e)}")
    
    # Back button
    if st.button("← Voltar ao Cadastro"):
        st.query_params.clear()
        st.rerun()

if __name__ == "__main__":
    main()
