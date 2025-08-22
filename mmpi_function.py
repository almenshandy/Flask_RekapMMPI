import re
import pdfplumber

def process_filename(filename):
    parts = filename.split('-')  # Membagi nama file dengan pemisah '-'
    if len(parts) >= 6:
        # Mengambil 11 karakter pertama dari filename untuk no_test
        no_test = '-'.join(parts[:4])
        # Mengambil bagian username
        username = parts[4]
        # Mengambil bagian kode proyek
        kode_proyek = '-'.join(parts[5:]).split('_')[0]
        return {'no_test': no_test, 'username': username, 'kode_proyek': kode_proyek}
    return None


# Function to extract text from a PDF file
def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
    return text


# Function to extract specific text from the PDF content
def validitas(text):
    lines = text.split('\n')
    capture = False
    extracted_text = []

    for line in lines:
        if "I. Validitas / Akurasi" in line:
            capture = True
            continue
        elif "II. Internal Pribadi" in line:
            capture = False

        if capture:
            extracted_text.append(line)

    result = '\n'.join(extracted_text).strip()
    return result if extracted_text else 'N/A'


def internal_pribadi(text):
    lines = text.split('\n')
    capture = False
    extracted_text = []

    for line in lines:
        if "II. Internal Pribadi" in line:
            capture = True
            continue
        elif "III. Hubungan Interpersonal" in line:
            capture = False

        if capture:
            extracted_text.append(line)

    result = '\n'.join(extracted_text).strip()
    return result if extracted_text else 'N/A'


def hub_interperson(text):
    lines = text.split('\n')
    capture = False
    extracted_text = []

    for line in lines:
        if "III. Hubungan Interpersonal" in line:
            capture = True
            continue
        elif "IV. Kapasitas Kerja" in line:
            capture = False

        if capture:
            extracted_text.append(line)

    result = '\n'.join(extracted_text).strip()
    return result if extracted_text else 'N/A'


def kinerja(text):
    lines = text.split('\n')
    capture = False
    extracted_text = []

    for line in lines:
        if "IV. Kapasitas Kerja" in line:
            capture = True
            continue
        elif "V. Klinis" in line:
            capture = False

        if capture:
            extracted_text.append(line)

    result = '\n'.join(extracted_text).strip()
    return result if extracted_text else 'N/A'

def klinis(text):
    # Mencari posisi "V. Klinis" dan "VI. Kesimpulan"
    start_index = text.find("V. Klinis")
    end_index = text.find("VI. Kesimpulan")

    # Jika "V. Klinis" ditemukan dan "VI. Kesimpulan" juga ditemukan
    if start_index != -1 and end_index != -1 and start_index < end_index:
        # Ekstrak teks antara dua subjudul
        extracted_text = text[start_index + len("V. Klinis"):end_index].strip()
        return extracted_text if extracted_text else 'N/A'
    else:
        return 'N/A'

def conclusion(text):
    # Mencari posisi "V. Klinis" dan "VI. Kesimpulan"
    start_index = text.find("VI. Kesimpulan")
    end_index = text.find("VII. Psikogram Potensi Fungsi Psikologik")

    # Jika "V. Klinis" ditemukan dan "VI. Kesimpulan" juga ditemukan
    if start_index != -1 and end_index != -1 and start_index < end_index:
        # Ekstrak teks antara dua subjudul
        extracted_text = text[start_index +
                              len("VI. Kesimpulan"):end_index].strip()
        return extracted_text if extracted_text else 'N/A'
    else:
        return 'N/A'


def psychogram(text):
    start_pattern = re.compile(r'VII\. Psikogram Potensi Fungsi Psikologik')
    end_pattern = re.compile(r'Ver\. MMPI-2,')

    start_match = start_pattern.search(text)
    end_match = end_pattern.search(
        text, start_match.end() if start_match else 0)

    if start_match and end_match:
        extracted_text = text[start_match.end():end_match.start()].strip()
        # Remove specific number series
        cleaned_text = re.sub(
            r'\b(10 20 30 40 50 60 70 80 90 100)\b', '', extracted_text)
        return cleaned_text
    return 'N/A'

def pq_value(text):
    # Mencari posisi "VI. Kesimpulan" dan "VII. Psikogram Potensi Fungsi Psikologik"
    start_index = text.find("VI. Kesimpulan")
    end_index = text.find("VII. Psikogram Potensi Fungsi Psikologik")

    # Jika "VI. Kesimpulan" dan "VII. Psikogram Potensi Fungsi Psikologik" ditemukan
    if start_index != -1 and end_index != -1 and start_index < end_index:
        # Ekstrak teks antara dua subjudul
        extracted_text = text[start_index +
                              len("VI. Kesimpulan"):end_index].strip()

        # Periksa apakah teks mengandung kalimat yang menyebutkan adanya psikopatologi
        if "Mungkin terdapat psikopatologi (gejala kejiwaan) yang disembunyikan." in extracted_text:
            return ' - '

        # Regex untuk menemukan nilai PQ
        pq_pattern = re.compile(r'\(PQ=(\d+)\)')
        pq_match = pq_pattern.search(extracted_text)

        # Jika nilai PQ ditemukan, kembalikan nilainya
        if pq_match:
            return int(pq_match.group(1))
        else:
            return ' - '
    else:
        return ' - '


def ambil_tingkat_stres(text):
    # Menentukan frasa penanda
    start_phrase1 = "2. Saat ini klien mengalami stres "
    start_phrase2 = "2. Saat ini klien mengalami stress "
    start_phrase3 = "2. Saat ini klien tidak mengalami stres"
    end_phrase = "3. Klien memiliki kapasitas kerja "

    # Mencari posisi frasa penanda
    if start_phrase1 in text:
        start_index = text.find(start_phrase1) + len(start_phrase1)
    elif start_phrase2 in text:
        start_index = text.find(start_phrase2) + len(start_phrase2)
    elif start_phrase3 in text:
        start_index = text.find(start_phrase3) + len(start_phrase3)
    else:
        return ' - '

    end_index = text.find(end_phrase)

    # Jika frasa penanda ditemukan
    if start_index != -1 and end_index != -1 and start_index < end_index:
        # Ekstrak teks antara dua frasa
        extracted_text = text[start_index:end_index].strip()
        return extracted_text if extracted_text else ' - '
    else:
        return ' - '
