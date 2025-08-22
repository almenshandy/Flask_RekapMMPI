from flask import flash
from PyPDF2 import PdfReader, PdfWriter
import io
import os
from io import BytesIO
import pythoncom
import win32com.client
import zipfile
import tempfile

# Fungsi untuk Swap PDF dengan Kondisi Tertentu
def swap_pages_if_condition_met(pdf_file):
    reader = PdfReader(pdf_file)
    writer = PdfWriter()

    num_pages = len(reader.pages)
    if num_pages < 2:
        return None, "File PDF harus memiliki minimal 2 halaman."

    pages = reader.pages
    indices = list(range(num_pages))

    # Aturan penukaran berdasarkan teks kondisi
    swap_map = {
        "LAPORAN TES PSIKOMETRIK MMPI-2": 0
    }

    if num_pages == 3:
        swap_map.update({
            "Psikogram Potensi Fungsi Psikologik": 1,
            "BASIC SCALES WITHOUT K": 2
        })
    elif num_pages == 2:
        swap_map.update({
            "BASIC SCALES WITHOUT K": 1
        })

    positions = {}  # Untuk menyimpan posisi halaman berdasarkan teks yang ditemukan
    
    # Cari posisi halaman yang mengandung teks-teks yang diinginkan
    for i, page in enumerate(pages):
        text = page.extract_text()
        for keyword, target_position in swap_map.items():
            if keyword in text:
                positions[target_position] = i

    # Cek apakah urutan halaman sudah benar
    swapped_indices = [positions.get(i, i) for i in range(num_pages)]
    if swapped_indices == indices:
        # Jika urutannya sudah benar, kembalikan file asli
        output_pdf = io.BytesIO()
        writer = PdfWriter()
        for page in pages:
            writer.add_page(page)
        writer.write(output_pdf)
        output_pdf.seek(0)
        return output_pdf, "Urutan halaman sudah benar, file tidak diubah."

    # Jika urutannya tidak benar, lakukan swap halaman
    if num_pages >= 2:
        for i in swapped_indices:
            writer.add_page(pages[i])

    output_pdf = io.BytesIO()
    writer.write(output_pdf)
    output_pdf.seek(0)

    result_message = "Penukaran halaman selesai."
    return output_pdf, result_message

# def swap_pages_if_condition_met(pdf_file):
#     reader = PdfReader(pdf_file)
#     writer = PdfWriter()

#     num_pages = len(reader.pages)
#     if num_pages < 2:
#         return None, "File PDF harus memiliki minimal 2 halaman."

#     pages = reader.pages
#     indices = list(range(num_pages))

#     # Aturan penukaran berdasarkan teks kondisi
#     swap_map = {
#         "LAPORAN TES PSIKOMETRIK MMPI 180 DIAGNOSTIK": 0
#     }

#     if num_pages == 3:
#         swap_map.update({
#             "Psikogram Potensi Fungsi Psikologik": 1,
#             "BASIC SCALES WITHOUT K": 2
#         })
#     elif num_pages == 2:
#         swap_map.update({
#             "BASIC SCALES WITHOUT K": 1
#         })

#     positions = {}
#     for i, page in enumerate(pages):
#         text = page.extract_text()
#         for keyword, target_position in swap_map.items():
#             if keyword in text:
#                 positions[target_position] = i

#     swapped_indices = [positions.get(i, i) for i in range(num_pages)]
#     if swapped_indices == indices:
#         return None, "Urutan halaman sudah benar, file dilewati."

#     for i in swapped_indices:
#         writer.add_page(pages[i])

#     output_pdf = io.BytesIO()
#     writer.write(output_pdf)
#     output_pdf.seek(0)
#     return output_pdf, "Penukaran halaman selesai."

# # Fungsi untuk mengonversi file Word ke PDF dan mengemasnya dalam ZIP
# def convert_and_zip(uploaded_files):
#     # Inisialisasi buffer ZIP
#     zip_buffer = BytesIO()

#     # Inisialisasi COM
#     pythoncom.CoInitialize()
#     try:
#         word = win32com.client.Dispatch("Word.Application")
#         word.Visible = False

#         # Buka arsip ZIP di buffer
#         with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
#             for uploaded_file in uploaded_files:
#                 # Simpan file Word sementara di disk
#                 temp_input_file = tempfile.NamedTemporaryFile(
#                     delete=False, suffix=".docx")
#                 temp_input_file.write(uploaded_file.read())
#                 temp_input_file.close()

#                 # Tentukan nama file PDF sementara
#                 temp_output_file = tempfile.NamedTemporaryFile(
#                     delete=False, suffix=".pdf")
#                 temp_output_file.close()

#                 try:
#                     # Buka dokumen Word dari file sementara dan konversi ke PDF
#                     doc = word.Documents.Open(temp_input_file.name)
#                     # Simpan ke file PDF sementara
#                     doc.SaveAs(temp_output_file.name, FileFormat=17)
#                     doc.Close()

#                     # Baca PDF dari file sementara dan tambahkan ke ZIP
#                     with open(temp_output_file.name, 'rb') as pdf_file:
#                         pdf_data = pdf_file.read()
#                         pdf_filename = f"{os.path.splitext(uploaded_file.filename)[0]}.pdf"
#                         zipf.writestr(pdf_filename, pdf_data)
#                 finally:
#                     # Hapus file sementara
#                     os.unlink(temp_input_file.name)
#                     os.unlink(temp_output_file.name)

#     except Exception as e:
#         flash(f"Error during conversion: {e}", "danger")
#     finally:
#         word.Quit()
#         pythoncom.CoUninitialize()

#     # Kembalikan buffer ZIP
#     return zip_buffer