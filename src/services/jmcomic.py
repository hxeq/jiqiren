# JMComic 漫画下载/搜索服务
import re
import shutil
from pathlib import Path
import jmcomic
from src.config import _jm_option, _jm_pdf_dir


def download_jm_by_id(content_id):
    if _jm_option is None:
        raise RuntimeError("JM下载未配置，请检查option.yml")

    client = _jm_option.build_jm_client()
    album_detail = client.get_album_detail(str(content_id))
    page_count = len(album_detail)
    if page_count > 500:
        raise RuntimeError(f"本子共{page_count}页，超过500页限制，不予下载")

    base_dir = Path(_jm_pdf_dir)
    for item in base_dir.iterdir():
        if item.is_dir() and item.name != "_tmp":
            shutil.rmtree(item, ignore_errors=True)

    try:
        album, _ = jmcomic.download_album(str(content_id), _jm_option)
    except Exception:
        import logging
        logging.getLogger(__name__).warning("部分章节下载失败，使用已下载的图片生成PDF", exc_info=True)
        album = album_detail

    pdf_paths = _generate_chapter_pdfs(album)
    return album.name, pdf_paths


def _generate_chapter_pdfs(album):
    import img2pdf
    from PIL import Image

    album_id = album.id
    base_dir = Path(_jm_pdf_dir)

    img_dirs = sorted(
        [d for d in base_dir.iterdir() if d.is_dir() and d.name != "_tmp"],
        key=lambda d: d.name,
    )

    if not img_dirs:
        raise RuntimeError(f"未找到下载的章节目录: {base_dir}")

    MAX_PIX = 10000
    tmp_dir = base_dir / "_tmp"
    tmp_dir.mkdir(exist_ok=True)

    pdf_paths = []

    for subdir in img_dirs:
        img_files = sorted(
            [f for f in subdir.iterdir() if f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp')],
            key=lambda f: f.name,
        )
        if not img_files:
            continue

        chapter_name = re.sub(r'[<>:"/\\|?*]', '', subdir.name)[:100]
        pdf_path = base_dir / f"{chapter_name}.pdf"

        converted = []
        try:
            for img_path in img_files:
                img = Image.open(img_path)
                w, h = img.size
                dpi_x, dpi_y = img.info.get('dpi', (72, 72))
                dpi_x = max(dpi_x, 1)
                dpi_y = max(dpi_y, 1)
                if max(w, h) > MAX_PIX:
                    scale = MAX_PIX / max(w, h)
                    img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
                    tmp_path = tmp_dir / f"resized_{img_path.name}"
                    img.save(tmp_path)
                    converted.append(tmp_path)
                else:
                    converted.append(img_path)

            with open(pdf_path, 'wb') as out:
                out.write(img2pdf.convert([str(p) for p in converted]))

            if pdf_path.stat().st_size >= 1024:
                pdf_paths.append(pdf_path)
        finally:
            for f in tmp_dir.iterdir():
                f.unlink(missing_ok=True)

    tmp_dir.rmdir()

    if not pdf_paths:
        raise RuntimeError("PDF生成失败，未生成任何有效PDF")

    return pdf_paths


def get_album_info(content_id):
    """获取本子的标题和封面URL"""
    if _jm_option is None:
        raise RuntimeError("JM下载未配置，请检查option.yml")
    client = _jm_option.build_jm_client()
    album = client.get_album_detail(str(content_id))
    try:
        cover_base = f"https://{jmcomic.JmModuleConfig.DOMAIN_IMAGE_LIST[0]}/media/albums/"
    except Exception:
        cover_base = "https://cdn-msp2.18comic.vip/media/albums/"
    cover_url = f"{cover_base}{album.album_id}.jpg"
    return album.name, cover_url


def search_jm(keyword, page=1, limit=5):
    """搜索JM漫画"""
    if _jm_option is None:
        raise RuntimeError("JM搜索未配置，请检查option.yml")
    client = _jm_option.build_jm_client()
    search_page = client.search_site(keyword, page=page)
    items = []
    try:
        cover_base = f"https://{jmcomic.JmModuleConfig.DOMAIN_IMAGE_LIST[0]}/media/albums/"
    except Exception:
        cover_base = "https://cdn-msp2.18comic.vip/media/albums/"
    if search_page.is_single_album:
        album = search_page.single_album
        cover_url = f"{cover_base}{album.album_id}.jpg"
        items.append((str(album.album_id), str(album.name), cover_url))
    else:
        for album_id, album_name in search_page:
            cover_url = f"{cover_base}{album_id}.jpg"
            items.append((str(album_id), str(album_name), cover_url))
            if len(items) >= limit:
                break
    return items
