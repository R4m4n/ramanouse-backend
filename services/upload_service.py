import os
import uuid
from io import BytesIO

from flask import current_app
from PIL import Image, ImageOps

from app import db
from common.security import detect_cv_type, detect_image_magic
from models.media import MediaAsset

RESPONSIVE_WIDTHS = (400, 800, 1200)


class UploadValidationError(ValueError):
    pass


class UploadService:
    @staticmethod
    def save_private_cv(file_storage) -> tuple[str, str]:
        if not file_storage or not file_storage.filename:
            raise UploadValidationError('Please attach your CV (PDF, DOC, or DOCX).')

        max_bytes = current_app.config['MAX_CV_MB'] * 1024 * 1024
        raw = file_storage.read(max_bytes + 1)
        if not raw:
            raise UploadValidationError('Uploaded CV file is empty.')
        if len(raw) > max_bytes:
            raise UploadValidationError(f"CV exceeds maximum size of {current_app.config['MAX_CV_MB']} MB.")

        detected = detect_cv_type(raw[:16], file_storage.filename)
        if not detected:
            raise UploadValidationError('CV must be a valid PDF, DOC, or DOCX file.')

        _mime, ext = detected
        safe_name = f'{uuid.uuid4().hex}{ext}'
        private_dir = current_app.config['UPLOAD_PRIVATE_DIR']
        os.makedirs(private_dir, exist_ok=True)
        dest_path = os.path.join(private_dir, safe_name)
        with open(dest_path, 'wb') as f:
            f.write(raw)

        return safe_name, os.path.basename(file_storage.filename)[:255]

    @staticmethod
    def resolve_private_cv_path(stored_name: str) -> str | None:
        if not stored_name:
            return None
        clean_name = os.path.basename(stored_name)
        private_dir = os.path.abspath(current_app.config['UPLOAD_PRIVATE_DIR'])
        candidate = os.path.abspath(os.path.join(private_dir, clean_name))
        if not candidate.startswith(private_dir + os.sep):
            return None
        return candidate if os.path.isfile(candidate) else None

    @staticmethod
    def save_public_image(
        file_storage,
        alt: str = '',
        uploaded_by_id: int | None = None,
        subdir: str = 'media',
    ) -> MediaAsset:
        if not file_storage or not file_storage.filename:
            raise UploadValidationError('Please select an image file.')

        max_bytes = current_app.config['MAX_UPLOAD_IMAGE_MB'] * 1024 * 1024
        raw = file_storage.read(max_bytes + 1)
        if not raw:
            raise UploadValidationError('Image file is empty.')
        if len(raw) > max_bytes:
            raise UploadValidationError(f"Image exceeds {current_app.config['MAX_UPLOAD_IMAGE_MB']} MB.")
        if not detect_image_magic(raw[:16]):
            raise UploadValidationError('Only PNG, JPEG, and WebP images are supported.')

        try:
            img = Image.open(BytesIO(raw))
            img = ImageOps.exif_transpose(img)
        except Exception as exc:
            raise UploadValidationError('Unable to decode image file.') from exc

        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGBA' if 'A' in img.getbands() else 'RGB')

        token = uuid.uuid4().hex
        public_root = current_app.config['UPLOAD_PUBLIC_DIR']
        target_dir = os.path.join(public_root, subdir)
        os.makedirs(target_dir, exist_ok=True)
        url_prefix = current_app.config['UPLOAD_PUBLIC_URL_PREFIX']

        main_filename = f'{token}.webp'
        main_disk_path = os.path.join(target_dir, main_filename)
        img.save(main_disk_path, format='WEBP', quality=86, method=6)
        width, height = img.size

        variants: dict[str, str] = {}
        for target_w in RESPONSIVE_WIDTHS:
            if width > target_w:
                ratio = target_w / float(width)
                target_h = max(1, int(round(height * ratio)))
                resized = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
                v_name = f'{token}-{target_w}w.webp'
                resized.save(os.path.join(target_dir, v_name), format='WEBP', quality=84, method=6)
                variants[f'w{target_w}'] = f'{url_prefix}/{subdir}/{v_name}'

        public_url = f'{url_prefix}/{subdir}/{main_filename}'
        asset = MediaAsset(
            path=public_url,
            variants=variants,
            mime='image/webp',
            width=width,
            height=height,
            alt=(alt or '').strip()[:280],
            uploaded_by=uploaded_by_id,
        )
        db.session.add(asset)
        db.session.commit()
        return asset
