# Sumber data dan atribusi

## OpenJLPT

Database kosakata, kanji, pola tata bahasa, dan contoh kalimat JLPT N5–N1 menggunakan [OpenJLPT](https://github.com/evanclan/OpenJLPT).

- Isi: 7.808 kosakata, 2.383 kanji, 526 pola tata bahasa (jumlah berdasarkan rilis sumber yang digunakan).
- Sumber upstream: JMdict, KANJIDIC2, Jonathan Waller's JLPT lists, dan Tatoeba.
- Lisensi dataset: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).
- Tingkat JLPT adalah perkiraan komunitas; JLPT tidak menerbitkan daftar resmi kosakata/kanji/grammar sejak 2010.
- Contoh kalimat Tatoeba mengikuti lisensi dan atribusi sumbernya.

Atribusi: Contains data from OpenJLPT (https://github.com/evanclan/OpenJLPT), licensed under CC BY-SA 4.0, using JMdict and KANJIDIC2 (EDRDG), Jonathan Waller's JLPT lists, and Tatoeba.

## Terjemahan tata bahasa bahasa Indonesia

Seluruh 526 pola tata bahasa N5–N1 telah dilengkapi terjemahan Indonesia untuk arti, rumus pembentukan, catatan penggunaan, dan 1.526 contoh kalimat. Terjemahan disusun manual berdasarkan penjelasan sumber berbahasa Inggris. Terjemahan ini belum melalui penyuntingan profesional atau peninjauan penutur asli, sehingga tetap perlu proofreading.

## Kamus Jepang–Indonesia

Rencana integrasi terjemahan kosakata menggunakan [Jitendex JP-ID](https://github.com/philiaspaceai/jitendex-jp-id), CC BY-SA 4.0. Atribusi dan lisensi akan dipertahankan apabila data tersebut berhasil diproses dan disertakan.

## Catatan

Data sumber OpenJLPT menyediakan gloss bahasa Inggris. Sebanyak 7.520 entri kosakata dicocokkan dengan kamus Jitendex JP-ID. Entri yang tidak cocok dilengkapi dengan terjemahan otomatis dari gloss bahasa Inggris OpenJLPT pada saat proses build; empat entri terakhir dilengkapi secara manual. Terjemahan otomatis perlu ditinjau kembali dan tidak boleh dianggap sebagai terjemahan profesional.

## Arti kanji bahasa Indonesia

Data arti kanji bahasa Indonesia untuk 2.383 karakter menggunakan dataset [orme-jp/jlpt-kanji](https://github.com/orme-jp/jlpt-kanji), yang menyediakan arti dalam 44 bahasa.

- Lisensi: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).
- Arti bahasa Indonesia pada dataset ini diterjemahkan dengan bantuan LLM dan belum ditinjau penutur asli; perlakukan sebagai terjemahan awal yang perlu pemeriksaan.
- Sumber bacaan dan arti dasar: KANJIDIC2; contoh kata: JMdict; daftar level: Jonathan Waller.
- Atribusi: Contains data from orme-jp/jlpt-kanji (https://github.com/orme-jp/jlpt-kanji), licensed under CC BY-SA 4.0. Original sources include KANJIDIC2 (EDRDG) and JMdict.
