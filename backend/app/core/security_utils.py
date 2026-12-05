import os
import uuid
from io import BytesIO
from PIL import Image
from fastapi import HTTPException, UploadFile

from .i18n import t

# Formatos permitidos (Assinatura real do arquivo)
ALLOWED_FORMATS = {"PNG", "JPEG", "JPG"}

async def validate_image_file(
    file: UploadFile, 
    max_size_mb: int = 5, 
    min_width: int = None, 
    min_height: int = None,
    target_ratio: float = None,
    ratio_tolerance: float = 0.1
) -> bytes:
    """
    Valida se o arquivo enviado é realmente uma imagem (Magic Bytes),
    verifica o tamanho máximo, dimensões mínimas e proporção (opcional).
    Retorna o conteúdo em bytes.
    """
    # 1. Validar tamanho
    MAX_SIZE = max_size_mb * 1024 * 1024
    content = await file.read()
    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=400,
            detail=t("validation.file_max_size", max_size_mb=max_size_mb),
        )

    # 2. Validar Magic Bytes e Integridade
    try:
        img_data = BytesIO(content)
        img = Image.open(img_data)
        
        if img.format not in ALLOWED_FORMATS:
            raise HTTPException(status_code=400, detail=t("validation.invalid_image_format"))
        
        width, height = img.size
        
        # 3. Validar Dimensões Mínimas
        if min_width and width < min_width:
            raise HTTPException(
                status_code=400,
                detail=t("validation.image_min_width", min_width=min_width, width=width),
            )
        if min_height and height < min_height:
            raise HTTPException(
                status_code=400,
                detail=t("validation.image_min_height", min_height=min_height, height=height),
            )
            
        # 4. Validar Proporção (Aspect Ratio)
        if target_ratio:
            current_ratio = width / height
            if abs(current_ratio - target_ratio) > ratio_tolerance:
                ratio_desc = t("validation.ratio_horizontal") if target_ratio > 1 else t("validation.ratio_square")
                raise HTTPException(
                    status_code=400,
                    detail=t(
                        "validation.image_aspect_ratio",
                        ratio_desc=ratio_desc,
                        target_ratio=target_ratio,
                        current_ratio=f"{current_ratio:.2f}",
                    ),
                )
            
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail=t("validation.invalid_image_file"))

    return content

def get_secure_filename(original_filename: str, extension: str) -> str:
    """Gera um nome de arquivo único e seguro para evitar Path Traversal."""
    return f"{uuid.uuid4()}.{extension}"
