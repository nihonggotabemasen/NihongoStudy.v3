# Sumber data Nihongo Study

## Database Kanji (2.383 karakter)
- Dataset: [orme-jp/jlpt-kanji](https://github.com/orme-jp/jlpt-kanji)
- Lisensi: CC BY-SA 4.0.
- Sumber bacaan dan makna: KANJIDIC2; contoh kata: JMdict; level JLPT mengikuti daftar komunitas Jonathan Waller.
- Kolom arti bahasa Indonesia memakai kolom `id` yang disediakan dataset.
- Level JLPT bukan daftar resmi terbaru; JLPT tidak menerbitkan daftar kanji/vocabulary/grammar resmi sejak revisi 2010.

## Database Grammar (526 pola)
- Dataset: [wjdartmouth/JLPT (OpenJLPT)](https://github.com/wjdartmouth/JLPT)
- Dataset grammar mencakup 81 pola N5, 98 N4, 101 N3, 123 N2, dan 123 N1.
- Contoh kalimat, furigana, formasi, catatan dan gloss sumber disertakan.
- **Catatan bahasa:** gloss dan catatan grammar dari sumber masih dominan berbahasa Inggris. Sebagian padanan telah diterjemahkan ke bahasa Indonesia, tetapi belum seluruhnya ditinjau/diterjemahkan. Jangan menganggap penjelasan grammar sudah 100% bahasa Indonesia.
- Periksa lisensi dan ketentuan penggunaan sumber OpenJLPT sebelum distribusi di luar repo.

## Kosakata
- Database kosakata N5–N1 dan terjemahan Indonesia disimpan terpisah pada `n1.json`–`n5.json` dan `translations-id.json`.

## Batasan
Level JLPT untuk daftar kanji/kosakata/grammar merupakan pemetaan belajar komunitas, bukan daftar resmi yang diterbitkan JLPT. Mohon tinjau ulang terjemahan dan contoh sebelum dipakai sebagai materi ujian formal.


## Onomatope Jepang
- `onomatope.json` berisi 124 entri ungkapan onomatope/mimetik Jepang yang dikurasi untuk pembelajaran, mencakup giongo, giseigo, gitaigo, giyougo, dan gijougo. Arti dan contoh kalimat bahasa Indonesia disusun untuk aplikasi ini.
- Referensi klasifikasi dan contoh penggunaan: LBI FIB UI, “Onomatopoeia Jepang: Belajar Giongo dan Gitaigo lewat Makanan” (2026): https://lbifib.ui.ac.id/id/blog/artikel/onomatopoeia-jepang-belajar-giongo-dan-gitaigo-lewat-makanan-bagian-i
- Nippon.com, “The Fascinating World of Japanese Onomatopoeia”: https://www.nippon.com/en/views/b05602/
- Japan Society NYC, “Waku Waku Japanese - Language Lesson 44: Fun Onomatopoeia”: https://www.youtube.com/watch?v=eRKLDEbG_Ds
- Catatan cakupan: onomatope Jepang merupakan kelompok kosakata terbuka dengan ratusan ungkapan, variasi bentuk, dan nuansa makna. Dataset ini adalah kumpulan awal ungkapan umum, bukan klaim bahwa seluruh ungkapan yang ada telah tercakup.
