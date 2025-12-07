# generate_pdfs.py

import os
import logging
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from PIL import Image

logger = logging.getLogger(__name__)


def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)


def make_pdf(records, out_filepath, photos_dir):
    try:
        c = canvas.Canvas(out_filepath, pagesize=A4)
        width, height = A4

        title = os.path.basename(out_filepath)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(20*mm, height - 20*mm, title)
        c.setFont("Helvetica", 10)

        y_start = height - 35*mm
        x_photo = 20*mm
        x_text = 50*mm
        row_height = 25*mm
        per_page = int((y_start - 20*mm) // row_height)
        count = 0

        for rec in records:
            if count and count % per_page == 0:
                c.showPage()
                c.setFont("Helvetica-Bold", 14)
                c.drawString(20*mm, height - 20*mm, title)
                c.setFont("Helvetica", 10)

            y = y_start - (count % per_page) * row_height
            roll = rec["Roll"]
            name = rec["Name"]

            # PHOTO
            photo_path = os.path.join(photos_dir, f"{roll}.jpg")
            try:
                if os.path.exists(photo_path):
                    with Image.open(photo_path) as img:
                        max_w, max_h = 25*mm, 22*mm
                        w, h = img.size
                        ratio = min(max_w/w, max_h/h)
                        img = img.resize((int(w*ratio), int(h*ratio)))
                        temp_path = f"{photos_dir}/._temp_{roll}.png"
                        img.save(temp_path)
                        c.drawImage(temp_path, x_photo, y - 15*mm)
                        os.remove(temp_path)
                else:
                    c.rect(x_photo, y - 10*mm, 25*mm, 18*mm)
                    c.drawString(x_photo + 2*mm, y - 2*mm, "Photo missing")
            except Exception:
                logger.exception("Photo error: %s", roll)
                c.rect(x_photo, y - 10*mm, 25*mm, 18*mm)

            # TEXT
            c.drawString(x_text, y, f"Name: {name}")
            c.drawString(x_text, y - 8*mm, f"Roll: {roll}")

            # SIGNATURE
            c.line(width - 80*mm, y - 4*mm, width - 20*mm, y - 4*mm)
            c.drawString(width - 80*mm, y + 4*mm, "Sign:")

            count += 1

        c.save()
    except Exception:
        logger.exception("PDF creation failed: %s", out_filepath)


def generate_all_pdfs(df, photos_dir="photos", out_dir="output_pdfs"):
    ensure_dir(out_dir)

    grouped = df.groupby(["Date", "Session", "Room", "SubjectCode"])

    for (date, session, room, subject), group in grouped:
        try:
            date_part = date.replace("-", "_")
            session_clean = session.replace(" ", "")
            room_clean = room.replace(" ", "")
            subject_clean = subject.replace(" ", "")

            filename = f"{date_part}_{session_clean}_{room_clean}_{subject_clean}.pdf"
            output_path = os.path.join(out_dir, filename)

            records = group[["Roll", "Name"]].to_dict("records")

            make_pdf(records, output_path, photos_dir)

        except Exception:
            logger.exception("PDF generation failed for %s", (date, session, room, subject))
