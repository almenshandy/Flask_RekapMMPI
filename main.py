from flask import Flask, request, render_template, redirect, url_for, flash, send_file, session
# from flask_cors import CORS
from flask_session import Session
# from redis import Redis
from mmpi_function import *
from function import *
# from assessment_func import *
from datetime import datetime
# from openpyxl import load_workbook
# from openpyxl.styles import Alignment
import mysql.connector
import logging
import pandas as pd
import os
import io
import zipfile


app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Needed for flash messages
# Configure server-side session storage (e.g., using filesystem)
app.config['SESSION_TYPE'] = 'filesystem'
# app.config['SESSION_TYPE'] = 'redis'
# Directory to store session files
app.config['SESSION_FILE_DIR'] = './.flask_session/'
app.config['SESSION_PERMANENT'] = True

# CORS(app)
Session(app)


@app.route('/')
def home():
    return render_template('home.html')

# Route untuk menampilkan file dalam folder yang dipilih


@app.route('/rename', methods=['GET', 'POST'])
def rename_files():
    files = []

    if request.method == 'POST':
        # Ambil semua file yang dipilih
        uploaded_files = request.files.getlist('folder')

        # Pastikan file dipilih
        if uploaded_files:
            # Ambil nama file dari input file
            for file in uploaded_files:
                # Ambil nama file tanpa folder
                file_name = os.path.basename(file.filename)
                files.append(file_name)
        else:
            flash(
                'Tidak ada file yang dipilih. Silakan pilih folder yang valid.', 'danger')

    # Enumerate file di backend sebelum dikirim ke template
    enumerated_files = [(index + 1, file) for index, file in enumerate(files)]

    return render_template('rename.html', files=enumerated_files)


# @app.route('/swappdf_mmpi2', methods=['GET', 'POST'])
# def swap_pdf_mmpi2():
#     if request.method == 'POST':
#         if 'pdf_files' not in request.files:
#             flash('Tidak ada file yang diunggah')
#             return redirect(request.url)

#         uploaded_files = request.files.getlist('pdf_files')
#         zip_buffer = io.BytesIO()

#         with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
#             file_processed = False

#             for file in uploaded_files:
#                 output_pdf, result_message = swap_pages_if_condition_met(file)
#                 if output_pdf and "Halaman telah ditukar" in result_message:
#                     file_processed = True
#                     zip_file.writestr(file.filename, output_pdf.getvalue())

#             if not file_processed:
#                 flash('Tidak ada file yang memenuhi kondisi untuk penukaran halaman.')
#                 return redirect(request.url)

#         zip_buffer.seek(0)
#         return send_file(zip_buffer, as_attachment=True, download_name='processed_files.zip', mimetype='application/zip')

#     return render_template('upload_swappdf.html')

@app.route('/swappdf_mmpi2', methods=['GET', 'POST'])
# def swap_pdf_mmpi2():
#     if request.method == 'POST':
#         if 'pdf_files' not in request.files:
#             flash('Tidak ada file yang diunggah.')
#             return redirect(request.url)

#         uploaded_files = request.files.getlist('pdf_files')
#         if not uploaded_files:
#             flash('Tidak ada file yang dipilih.')
#             return redirect(request.url)

#         zip_buffer = io.BytesIO()
#         file_processed = False

#         with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
#             for file in uploaded_files:
#                 if not file.filename.lower().endswith('.pdf'):
#                     flash(f'{file.filename} bukan file PDF.')
#                     continue

#                 file_bytes = io.BytesIO(file.read())
#                 output_pdf, result_message = swap_pages_if_condition_met(file_bytes)

#                 if output_pdf:
#                     file_processed = True
#                     zip_file.writestr(file.filename, output_pdf.getvalue())

#         if file_processed:
#             zip_buffer.seek(0)
#             return send_file(zip_buffer, as_attachment=True, download_name='processed_files.zip', mimetype='application/zip')
#         else:
#             flash('Tidak ada file yang memenuhi kondisi untuk penukaran halaman.')
#             return redirect(request.url)

#     return render_template('upload_swappdf.html')

def swap_pdf_mmpi2():
    if request.method == 'POST':
        if 'pdf_files' not in request.files:
            flash('Tidak ada file yang diunggah.')
            return redirect(request.url)

        uploaded_files = request.files.getlist('pdf_files')
        if not uploaded_files:
            flash('Tidak ada file yang dipilih.')
            return redirect(request.url)

        zip_buffer = io.BytesIO()
        file_processed = False

        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for file in uploaded_files:
                if not file.filename.lower().endswith('.pdf'):
                    flash(f'{file.filename} bukan file PDF.')
                    continue

                file_bytes = io.BytesIO(file.read())
                output_pdf, result_message = swap_pages_if_condition_met(file_bytes)

                if output_pdf:  # Tambahkan hanya file yang diproses
                    file_processed = True
                    zip_file.writestr(file.filename, output_pdf.getvalue())
                elif result_message == "Urutan halaman sudah benar, file dilewati.":
                    flash(f'{file.filename} dilewati karena urutan halaman sudah benar.')

        if file_processed:
            zip_buffer.seek(0)
            return send_file(zip_buffer, as_attachment=True, download_name='processed_files.zip', mimetype='application/zip')
        else:
            flash('Tidak ada file yang diproses.')
            return redirect(request.url)

    return render_template('upload_swappdf.html')


@app.route('/proses_file', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'files' not in request.files:
            flash('No file part')
            return redirect(request.url)
        
        files = request.files.getlist('files')
        if not any(file.filename for file in files):
            flash('No selected file')
            return redirect(request.url)

        file_data = []
        for index, file in enumerate(files):
            if file.filename == '':
                flash('No selected file')
                continue
            if file and file.filename.endswith('.pdf'):
                if file.mimetype != 'application/pdf':
                    flash('Invalid file type')
                    continue
                # Extract information from filename
                extracted_info = process_filename(file.filename)
                if extracted_info:
                    extracted_text = extract_text_from_pdf(file)
                    validity_accuracy = validitas(extracted_text)
                    internal = internal_pribadi(extracted_text)
                    interpersonal = hub_interperson(extracted_text)
                    kap_kerja = kinerja(extracted_text)
                    klinikal = klinis(extracted_text)
                    kesimpulan = conclusion(extracted_text)
                    psikogram = psychogram(extracted_text)
                    pq = pq_value(extracted_text)
                    stres = ambil_tingkat_stres(extracted_text)
                    file_data.append({
                        'no': index + 1,
                        'kode_proyek': extracted_info['kode_proyek'],
                        'no_test': extracted_info['no_test'],
                        'username': extracted_info['username'],
                        'hasil_teks': extracted_text,
                        'validitas': validity_accuracy,
                        'internal': internal,
                        'interpersonal': interpersonal,
                        'kap_kerja': kap_kerja,
                        'klinik': klinikal,
                        'kesimpulan': kesimpulan,
                        'psikogram': psikogram,
                        'nilai_pq': pq,
                        'tingkat_stres': stres
                    })
                else:
                    flash('Filename format is incorrect for file: ' + file.filename)
            else:
                flash('Only PDF files are allowed')

        if file_data:
            session['file_data'] = file_data  # Simpan data dalam session
            return redirect(url_for('show_results'))  # Arahkan ke halaman result
        else:
            flash('No valid PDF files were uploaded')
            return redirect(request.url)

    return render_template('upload.html')


@app.route('/result')
def show_results():
    file_data = session.get('file_data', None)
    if file_data:
        return render_template('result.html', data=file_data)
    else:
        return redirect(url_for('upload_file'))



@app.route('/lihat_data')
def view_database():
    conn = mysql.connector.connect(
        host="145.14.154.207",
        user="u454747069_qhrmilsp",
        password="374@Lsp374",
        database="u454747069_qhrmilsp"
    )
    cursor = conn.cursor()
    
    # Ambil seluruh data dari tabel rekapmmpi
    cursor.execute("SELECT * FROM rekapmmpi")
    data = cursor.fetchall()
    
    # Hitung jumlah baris
    cursor.execute("SELECT COUNT(*) FROM rekapmmpi")
    row_count = cursor.fetchone()[0]  # Ambil hasil jumlah baris
    
    cursor.close()
    conn.close()
    
    # Kirim data dan jumlah baris ke template
    return render_template('view_database.html', data=data, row_count=row_count)



# ---------------------------------------------------- FUNGSI LAIN ---------------------------------------------------- #

@app.route('/save_to_db', methods=['POST'])
def save_to_db():
    connection = mysql.connector.connect(
        host="145.14.154.207",
        user="u454747069_qhrmilsp",
        password="374@Lsp374",
        database="u454747069_qhrmilsp"
    )
    cursor = connection.cursor()

    # Query to save data
    query = """
    INSERT INTO rekapmmpi (kode_proyek, no_test, username, validitas, internal_pribadi, interpersonal, kapasitas_kerja, klinis, kesimpulan, psikogram, nilai_pq, tingkat_stres)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    # Prepare data to insert
    data_to_insert = [
        (
            item['kode_proyek'], item['no_test'], item['username'], item['validitas'], item['internal'],
            item['interpersonal'], item['kap_kerja'], item['klinik'], item['kesimpulan'],
            item['psikogram'], item['nilai_pq'], item['tingkat_stres']
        ) for item in session['file_data']
    ]

    try:
        cursor.executemany(query, data_to_insert)
        connection.commit()
    except mysql.connector.Error as err:
        # Log only if an error occurs
        logging.error(f"Failed to save data: {err}")
        flash("An error occurred while saving data to the database", "error")
    finally:
        cursor.close()
        connection.close()

    flash("Data successfully saved to the database")
    return redirect(url_for('upload_file'))

@app.route('/export_excel', methods=['POST'])
def export_to_excel():
    # Mendapatkan data dari session
    file_data = session.get('file_data', [])
    
    # Buat DataFrame dari session['file_data']
    df = pd.DataFrame(file_data, columns=[
        'no', 'kode_proyek', 'no_test', 'username', 'validitas', 'internal', 
        'interpersonal', 'kap_kerja', 'klinik', 'kesimpulan', 'psikogram', 'nilai_pq', 'tingkat_stres'
    ])
    
    # Ekspor ke file Excel
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False)
    
    output.seek(0)
    
    return send_file(output, download_name="extracted_data.xlsx", as_attachment=True)

@app.route('/db_to_excel', methods=['POST'])
def db_to_excel():
    conn = mysql.connector.connect(
        host="145.14.154.207",
        user="u454747069_qhrmilsp",
        password="374@Lsp374",
        database="u454747069_qhrmilsp"
    )
    
    # Query untuk mengambil semua data
    query = "SELECT * FROM rekapmmpi"
    df = pd.read_sql(query, conn)
    conn.close()
    
    # Ekspor ke file Excel
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Sheet1')
    
    output.seek(0)
    
    return send_file(output, download_name="extracted_data.xlsx", as_attachment=True)

@app.route('/search', methods=['GET'])
def search():
    query = request.args.get('query', '').strip()  # Get the search query from the URL parameters
    if not query:
        flash("Please enter a search term")
        return redirect(url_for('view_database'))  # Redirect to the main page if no search term is provided
    connection = mysql.connector.connect(
        host="145.14.154.207",
        user="u454747069_qhrmilsp",
        password="374@Lsp374",
        database="u454747069_qhrmilsp"
    )
    cursor = connection.cursor()

    # Search query to find matches in 'no_test' or 'username'
    search_query = """
    SELECT * FROM rekapmmpi
    WHERE no_test LIKE %s OR username LIKE %s
    """
    like_query = f"%{query}%"
    cursor.execute(search_query, (like_query, like_query))
    results = cursor.fetchall()

    cursor.close()
    connection.close()

    # Render the template with the search results
    return render_template('view_database.html', data=results)

# ---------------------------------------------------- BAHAYA !!!!!!!!!!! ---------------------------------------------------- #
@app.route('/hapus_data',methods=['GET'])
def truncate_table():
    connection = mysql.connector.connect(
        host="145.14.154.207",
        user="u454747069_qhrmilsp",
        password="374@Lsp374",
        database="u454747069_qhrmilsp"
    )
    cursor = connection.cursor()

    try:
        # Query untuk truncate tabel
        cursor.execute("TRUNCATE TABLE rekapmmpi")
        connection.commit()
        
        flash("Data successfully deleted from the table", "success")
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash("Failed to delete data from the table", "error")
    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('view_database'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port='2010', debug=True)
