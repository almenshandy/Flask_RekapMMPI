document.addEventListener("DOMContentLoaded", function () {
  var table = document.querySelector("table");
  var headers = table.querySelectorAll("th");
  var cells = table.querySelectorAll("td");

  function adjustColumnWidths() {
    // Atur lebar kolom berdasarkan lebar sel
    headers.forEach(function (header, index) {
      var maxWidth = header.offsetWidth;
      cells.forEach(function (cell) {
        if (cell.cellIndex === index) {
          maxWidth = Math.max(maxWidth, cell.scrollWidth);
        }
      });
      header.style.width = maxWidth + "px";
      table
        .querySelectorAll("td:nth-child(" + (index + 1) + ")")
        .forEach(function (td) {
          td.style.width = maxWidth + "px";
        });
    });
  }

  adjustColumnWidths();
  window.addEventListener("resize", adjustColumnWidths); // Perbarui lebar kolom saat jendela diubah ukurannya
});


// Animasi Loading Untuk Upload & Proses MMPI
document.getElementById('upload-form').addEventListener('submit', function(event) {
    event.preventDefault(); // Mencegah pengiriman formulir default
    
    // Tampilkan animasi loading
    Swal.fire({
        title: 'Mengunggah file...',
        text: 'Mohon tunggu sebentar.',
        allowOutsideClick: false, // Mencegah klik di luar popup
        didOpen: () => {
            Swal.showLoading(); // Memunculkan animasi loading
        }
    });
    
    // Ambil data dari form
    const formData = new FormData(this);

    // Lakukan request fetch untuk upload
    fetch(this.action, {
        method: 'POST',
        body: formData
    }).then(response => {
        Swal.close(); // Menutup animasi loading setelah respons diterima
        if (response.ok) {
            Swal.fire({
                icon: 'success',
                title: 'Berhasil!',
                text: 'File berhasil diunggah.',
            }).then(() => {
                // Tindakan selanjutnya, misalnya refresh halaman
                window.location.reload();
            });
        } else {
            Swal.fire({
                icon: 'error',
                title: 'Gagal!',
                text: 'File gagal diunggah.',
            });
        }
    }).catch(error => {
        Swal.close(); // Menutup animasi loading jika terjadi error
        Swal.fire({
            icon: 'error',
            title: 'Error!',
            text: 'Terjadi kesalahan yang tidak terduga.',
        });
    });
});

// Pop Up Sukses Simpan DB
document.getElementById('save-form').addEventListener('submit', function(event) {
    event.preventDefault(); // Mencegah pengiriman formulir default
    
    // Tampilkan animasi loading
    Swal.fire({
        title: 'Menyimpan data...',
        text: 'Mohon tunggu sebentar.',
        allowOutsideClick: false, // Mencegah klik di luar popup
        didOpen: () => {
            Swal.showLoading(); // Memunculkan animasi loading
        }
    });
    
    fetch(this.action, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: new URLSearchParams(new FormData(this)).toString(),
    }).then(response => {
        Swal.close(); // Menutup animasi loading setelah respons diterima
        if (response.ok) {
            Swal.fire({
                icon: 'success',
                title: 'Berhasil!',
                text: 'Data berhasil disimpan ke database.',
            }).then(() => {
                // Redirect atau tindakan lainnya
                window.location.reload();
            });
        } else {
            Swal.fire({
                icon: 'error',
                title: 'Gagal!',
                text: 'Data gagal disimpan ke database.',
            });
        }
    }).catch(error => {
        Swal.close(); // Menutup animasi loading jika terjadi error
        Swal.fire({
            icon: 'error',
            title: 'Error!',
            text: 'Terjadi kesalahan yang tidak terduga.',
        });
    });
});

// POP UP TRUNCATE TABLE
document.querySelector('form[action="/hapus_data"]').addEventListener('submit', function(event) {
  event.preventDefault();
  
  Swal.fire({
      title: 'Apakah Anda yakin?',
      text: "Data yang sudah dihapus tidak bisa dikembalikan!",
      icon: 'warning',
      showCancelButton: true,
      confirmButtonColor: '#d33',
      cancelButtonColor: '#3085d6',
      confirmButtonText: 'Ya, hapus!',
      cancelButtonText: 'Batal'
  }).then((result) => {
      if (result.isConfirmed) {
          this.submit();
      }
  });
});

document.querySelector('form[action="/hapus_data"]').addEventListener('submit', function(event) {
    event.preventDefault();
    
    Swal.fire({
        title: 'Apakah Anda yakin?',
        text: "Data yang sudah dihapus tidak bisa dikembalikan!",
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#d33',
        cancelButtonColor: '#3085d6',
        confirmButtonText: 'Ya, hapus!',
        cancelButtonText: 'Batal'
    }).then((result) => {
        if (result.isConfirmed) {
            this.submit();
        }
    });
});