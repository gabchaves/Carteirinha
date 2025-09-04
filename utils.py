from PIL import Image, ImageDraw, ImageFont
import qrcode
from qrcode.constants import ERROR_CORRECT_L
import io
import os
from typing import Dict, Any

def generate_id_card(form_data: Dict[str, Any], photo_image: Image.Image, qr_image: Image.Image) -> Image.Image:
    """
    Generate ID card image with user data, photo, and QR code
    
    Args:
        form_data: Dictionary containing user information
        photo_image: User's photo as PIL Image
        qr_image: QR code as PIL Image
        
    Returns:
        Generated ID card as PIL Image
    """
    try:
        # Load template (or create if doesn't exist)
        template_path = os.path.join("assets", "template_card.png")
        
        if os.path.exists(template_path):
            card = Image.open(template_path).convert("RGB")
        else:
            # Create a simple template if file doesn't exist
            card = create_default_template()
        
        # Ensure card is in RGB mode
        card = card.convert("RGB")
        draw = ImageDraw.Draw(card)
        
        # Define positions (adjust based on your template)
        photo_position = (50, 80)  # Position for user photo
        qr_position = (400, 80)    # Position for QR code
        
        # Text positions
        name_position = (50, 200)
        cpf_position = (50, 230)
        cadastro_position = (50, 260)
        artesanatos_position = (50, 290)
        
        # Process and paste user photo
        processed_photo = process_user_photo(photo_image, (120, 120))
        card.paste(processed_photo, photo_position)
        
        # Process and paste QR code
        processed_qr = qr_image.resize((100, 100), Image.Resampling.LANCZOS)
        card.paste(processed_qr, qr_position)
        
        # Load logo if available
        logo_path = os.path.join("assets", "logo.png")
        if os.path.exists(logo_path):
            logo = Image.open(logo_path).convert("RGBA")
            logo = logo.resize((60, 60), Image.Resampling.LANCZOS)
            # Paste logo with transparency support
            card.paste(logo, (20, 20), logo if logo.mode == 'RGBA' else None)
        
        # Try to load custom fonts, fall back to default if not available
        try:
            title_font = ImageFont.truetype("arial.ttf", 16)
            text_font = ImageFont.truetype("arial.ttf", 12)
        except:
            title_font = ImageFont.load_default()
            text_font = ImageFont.load_default()
        
        # Draw text information
        draw.text(name_position, f"Nome: {form_data['nome_completo']}", fill="black", font=title_font)
        
        # Mask CPF for privacy (show only first 3 and last 2 digits)
        cpf_masked = mask_cpf(form_data['cpf'])
        draw.text(cpf_position, f"CPF: {cpf_masked}", fill="black", font=text_font)
        
        if form_data.get('numero_cadastro'):
            draw.text(cadastro_position, f"Cadastro: {form_data['numero_cadastro']}", fill="black", font=text_font)
        
        # Limit artesanatos text length
        artesanatos_text = form_data['artesanatos']
        if len(artesanatos_text) > 30:
            artesanatos_text = artesanatos_text[:27] + "..."
        draw.text(artesanatos_position, f"Artesanatos: {artesanatos_text}", fill="black", font=text_font)
        
        return card
        
    except Exception as e:
        raise Exception(f"Erro ao gerar carteirinha: {str(e)}")

def process_user_photo(photo: Image.Image, target_size: tuple) -> Image.Image:
    """
    Process user photo for ID card (resize, crop to square, etc.)
    
    Args:
        photo: Original photo as PIL Image
        target_size: Target size as (width, height) tuple
        
    Returns:
        Processed photo as PIL Image
    """
    # Convert to RGB if necessary
    photo = photo.convert("RGB")
    
    # Get original dimensions
    width, height = photo.size
    
    # Calculate crop box for center square
    if width > height:
        # Landscape - crop width
        crop_size = height
        left = (width - crop_size) // 2
        top = 0
        right = left + crop_size
        bottom = crop_size
    else:
        # Portrait or square - crop height
        crop_size = width
        left = 0
        top = (height - crop_size) // 2
        right = crop_size
        bottom = top + crop_size
    
    # Crop to square
    photo_square = photo.crop((left, top, right, bottom))
    
    # Resize to target size
    photo_resized = photo_square.resize(target_size, Image.Resampling.LANCZOS)
    
    return photo_resized

def generate_qr_code(data: str) -> Image.Image:
    """
    Generate QR code image
    
    Args:
        data: Data to encode in QR code (usually a URL)
        
    Returns:
        QR code as PIL Image
    """
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        qr_image = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to RGB
        qr_image = qr_image.convert("RGB")
        
        return qr_image
        
    except Exception as e:
        raise Exception(f"Erro ao gerar QR code: {str(e)}")

def mask_cpf(cpf: str) -> str:
    """
    Mask CPF for privacy (show only first 3 and last 2 digits)
    
    Args:
        cpf: CPF string
        
    Returns:
        Masked CPF string
    """
    # Remove non-numeric characters
    cpf_numbers = ''.join(filter(str.isdigit, cpf))
    
    if len(cpf_numbers) >= 11:
        return f"{cpf_numbers[:3]}.***.***.{cpf_numbers[-2:]}"
    else:
        return "***.***.***-**"

def create_default_template() -> Image.Image:
    """
    Create a default ID card template when template file is not available
    
    Returns:
        Default template as PIL Image
    """
    # Create a simple template (adjust size as needed)
    width, height = 550, 350
    template = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(template)
    
    # Draw border
    border_color = "#2E86AB"
    draw.rectangle([10, 10, width-10, height-10], outline=border_color, width=3)
    
    # Draw header background
    header_height = 60
    draw.rectangle([10, 10, width-10, header_height], fill=border_color)
    
    # Try to load font for title
    try:
        title_font = ImageFont.truetype("arial.ttf", 20)
    except:
        title_font = ImageFont.load_default()
    
    # Draw title
    title_text = "CARTEIRINHA ARTIFIOS"
    draw.text((30, 25), title_text, fill="white", font=title_font)
    
    # Draw photo placeholder
    photo_placeholder = [50, 80, 170, 200]
    draw.rectangle(photo_placeholder, outline="#CCCCCC", width=2)
    draw.text((80, 130), "FOTO", fill="#CCCCCC")
    
    # Draw QR placeholder
    qr_placeholder = [400, 80, 500, 180]
    draw.rectangle(qr_placeholder, outline="#CCCCCC", width=2)
    draw.text((425, 120), "QR", fill="#CCCCCC")
    
    return template

def validate_image_upload(uploaded_file) -> bool:
    """
    Validate uploaded image file
    
    Args:
        uploaded_file: Streamlit uploaded file object
        
    Returns:
        True if valid, False otherwise
    """
    if uploaded_file is None:
        return False
    
    # Check file type
    allowed_types = ['image/jpeg', 'image/jpg', 'image/png']
    if uploaded_file.type not in allowed_types:
        return False
    
    # Check file size (max 10MB)
    max_size = 10 * 1024 * 1024  # 10MB in bytes
    if uploaded_file.size > max_size:
        return False
    
    # Try to open as image
    try:
        image = Image.open(uploaded_file)
        image.verify()  # Verify it's a valid image
        return True
    except:
        return False
