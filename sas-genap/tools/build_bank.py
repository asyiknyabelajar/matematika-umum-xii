#!/usr/bin/env python3
"""Bangun 1.000 soal prediksi orisinal (bukan salinan naskah ujian asli)."""
from __future__ import annotations
from collections import Counter
from fractions import Fraction as F
from math import comb, factorial, perm
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import hashlib, json, random

ROOT=Path(__file__).resolve().parent.parent
R=random.Random(20261216)
FNT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FNTB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font=lambda n,b=False:ImageFont.truetype(FNTB if b else FNT,n)
C='Kaidah Pencacahan'; P='Peluang'

def fmt(v):
    f=F(v)
    return str(f.numerator) if f.denominator==1 else f'{f.numerator}/{f.denominator}'

def question(stem,answer,explanation,topic,bab,level='C3',visual=None,unit=''):
    return dict(stem=stem,answer=fmt(answer),explanation=explanation,topic=topic,bab=bab,level=level,visual=visual,unit=unit)

# COUNTING — parameter choices yield exact combinatorics with no zero leading digits.
def c_outfit():
    a,b,c=R.randint(3,12),R.randint(2,10),R.randint(2,8)
    return question(f'Untuk kegiatan sekolah tersedia {a} pilihan kemeja, {b} celana, dan {c} pasang sepatu. Jika satu set pakaian terdiri dari masing-masing satu, ada berapa set berbeda?',a*b*c,f'Aturan perkalian: {a} × {b} × {c} = {a*b*c} set.','Aturan perkalian',C,'C2',('choices',[('Kemeja',a),('Celana',b),('Sepatu',c)]))
def c_add():
    a,b=R.randint(8,40),R.randint(7,32)
    context=R.choice([('perjalanan sekolah','rute bus','rute kereta'),('perpustakaan sekolah','judul buku fiksi','judul buku nonfiksi'),('kantin sekolah','menu utama','menu kudapan')])
    venue,x,y=context
    return question(f'Di {venue} tersedia {a} pilihan {x} dan {b} pilihan {y}. Jika siswa hanya boleh memilih tepat satu dari kedua kategori, berapa total pilihan yang tersedia?',a+b,f'Karena pilihan berasal dari kategori alternatif, gunakan penjumlahan: {a} + {b} = {a+b}.','Aturan penjumlahan',C,'C2',('choices',[('Kategori A',a),('Kategori B',b)]))
def c_repeat():
    n,k=R.randint(3,9),R.randint(3,6)
    konteks=R.choice(['presensi','loker','inventaris kelas','tiket acara','identitas kelompok'])
    return question(f'Kode digital {konteks} terdiri dari {k} karakter. Setiap karakter boleh dipilih dari {n} simbol dan simbol boleh berulang. Berapa banyak kode yang mungkin?',n**k,f'Setiap dari {k} tempat mempunyai {n} pilihan. Jadi {n}^{k} = {n**k} kode.','Pengisian tempat',C,'C3',('slots',dict(n=n,k=k,repeat=True)))
def c_unique_code():
    n,k=R.randint(6,10),R.randint(3,5)
    setting=R.choice(['laboratorium sekolah','perpustakaan digital','ruang OSIS','sistem presensi','bank soal'])
    return question(f'Untuk {setting}, kode akses sepanjang {k} karakter dibuat dari {n} simbol berbeda. Simbol yang sama tidak boleh digunakan dua kali. Berapa banyak kode berbeda?',perm(n,k),f'Urutan berpengaruh, tanpa pengulangan: P({n},{k}) = {n}!/({n}-{k})! = {perm(n,k)}.','Permutasi',C,'C3',('slots',dict(n=n,k=k,repeat=False)))
def c_roles():
    n,k=R.randint(7,18),R.randint(2,5)
    acara=R.choice(['pentas seni','studi wisata','pameran sains','festival bahasa','kegiatan kelas','klub olahraga'])
    return question(f'Pada {acara}, dari {n} calon pengurus dipilih {k} orang untuk mengisi {k} jabatan yang berbeda. Seseorang hanya boleh memegang satu jabatan. Berapa cara penetapannya?',perm(n,k),f'Jabatan membedakan urutan, sehingga digunakan permutasi P({n},{k}) = {perm(n,k)}.','Permutasi',C,'C3',('choices',[('Calon',n),('Jabatan',k)]))
def c_committee():
    n,k=R.randint(10,25),R.randint(2,6)
    return question(f'Sebuah kelas memiliki {n} calon peserta dan harus memilih {k} wakil tanpa jabatan khusus. Berapa kelompok wakil yang mungkin?',comb(n,k),f'Urutan anggota tidak penting, gunakan kombinasi C({n},{k}) = {comb(n,k)}.','Kombinasi',C,'C2',('choices',[('Calon',n),('Dipilih',k)]))
def c_rank():
    n,k=R.randint(8,19),R.randint(2,5)
    acara=R.choice(['lomba pidato','kompetisi matematika','festival olahraga','lomba cerdas cermat','turnamen kelas'])
    return question(f'{acara.capitalize()} diikuti {n} peserta. Panitia menentukan peringkat 1 sampai {k} tanpa hasil seri. Berapa susunan pemenang yang mungkin?',perm(n,k),f'Peringkat 1 sampai {k} berbeda, sehingga banyak susunan P({n},{k}) = {perm(n,k)}.','Permutasi',C,'C3')
def c_circle():
    n=R.randint(5,11); scene=R.choice(['diskusi kelas','rapat kepanitiaan','pertemuan klub','makan bersama','rapat OSIS','forum belajar','latihan debat','simulasi sidang','pertemuan panitia'])
    return question(f'Sebanyak {n} siswa duduk mengelilingi meja bundar dalam {scene}. Susunan yang hanya berbeda karena rotasi dianggap sama. Ada berapa susunan duduk?',factorial(n-1),f'Kunci satu posisi agar rotasi tidak dihitung berulang. Ada ({n}-1)! = {factorial(n-1)} susunan.','Permutasi siklis',C,'C3',('circle',n))
def c_multiset():
    a,b,c=R.randint(2,5),R.randint(2,5),R.randint(1,4); n=a+b+c; v=factorial(n)//(factorial(a)*factorial(b)*factorial(c))
    return question(f'Dibuat rangkaian {n} keping dalam satu baris: {a} merah identik, {b} biru identik, dan {c} hijau identik. Berapa susunan warna berbeda?',v,f'Total {n} posisi; pertukaran warna yang sama tidak menghasilkan susunan baru. {n}!/({a}!×{b}!×{c}!) = {v}.','Permutasi unsur sama',C,'C4',('colored',dict(red=a,blue=b,green=c)))
def c_together():
    n=R.randint(5,11)
    return question(f'{n} siswa berbeda berdiri dalam satu baris. Dua siswa tertentu harus selalu berdampingan. Berapa susunan yang memenuhi?',2*factorial(n-1),f'Anggap dua siswa sebagai satu blok: tersisa {n-1} objek yang dapat diurutkan ({n-1})! cara. Urutan di dalam blok 2!, hasil = {2*factorial(n-1)}.','Permutasi bersyarat',C,'C4')
def c_apart():
    n=R.randint(5,11); v=factorial(n)-2*factorial(n-1)
    return question(f'Dari {n} siswa berbeda yang berbaris, dua siswa tertentu tidak boleh berdampingan. Berapa banyak urutan yang memenuhi?',v,f'Semua susunan {n}! dikurangi susunan dua siswa berdampingan 2×({n}-1)!. Hasil = {v}.','Permutasi bersyarat',C,'C4')
def c_groups():
    a,b=R.randint(7,16),R.randint(6,15); r,s=R.randint(2,4),R.randint(1,3)
    v=comb(a,r)*comb(b,s)
    return question(f'Terdapat {a} siswa kelompok A dan {b} siswa kelompok B. Panitia perlu memilih tepat {r} dari A dan {s} dari B. Berapa panitia berbeda yang mungkin?',v,f'Pilih tiap kategori, lalu kalikan: C({a},{r})×C({b},{s}) = {v}.','Kombinasi berkondisi',C,'C4',('choices',[('Kelompok A',a),('Kelompok B',b),('A dipilih',r),('B dipilih',s)]))
def c_atleast():
    a,b,k=R.randint(4,12),R.randint(7,18),R.randint(2,5); v=comb(a+b,k)-comb(b,k)
    return question(f'Sebuah tim beranggotakan {k} orang dipilih dari {a} anggota klub sains dan {b} anggota klub seni. Tim wajib memuat sedikitnya satu anggota klub sains. Berapa tim yang mungkin?',v,f'Semua C({a+b},{k}) = {comb(a+b,k)} dikurangi tim tanpa anggota sains C({b},{k}) = {comb(b,k)}. Jadi {v}.','Kombinasi bersyarat',C,'C4',('choices',[('Sains',a),('Seni',b),('Tim',k)]))
def c_atmost():
    a,b,k=R.randint(4,13),R.randint(7,17),R.randint(2,5); v=comb(b,k)+a*comb(b,k-1)
    return question(f'Dari {a} siswa kelas A dan {b} siswa kelas B akan dipilih {k} peserta. Aturannya paling banyak satu peserta dari kelas A. Berapa pilihan kelompok?',v,f'Kasus 0 A: C({b},{k})={comb(b,k)}. Kasus 1 A: {a}×C({b},{k-1})={a*comb(b,k-1)}. Total {v}.','Kombinasi bersyarat',C,'C4')
def c_choose_after_roles():
    n=R.randint(9,17); r=R.randint(2,4); v=perm(n,2)*comb(n-2,r)
    return question(f'Dari {n} calon, dipilih ketua dan sekretaris (jabatan berbeda), lalu {r} anggota biasa dari calon tersisa. Berapa susunan kepanitiaan yang mungkin?',v,f'Tentukan jabatan P({n},2)={perm(n,2)}, lalu anggota biasa C({n-2},{r})={comb(n-2,r)}. Total {v}.','Permutasi dan kombinasi',C,'C4')
def c_even_digits():
    n=R.randint(6,9); k=R.randint(3,5); e=n//2; v=e*perm(n-1,k-1)
    return question(f'Dari angka 1 sampai {n} dibuat bilangan {k} digit berbeda tanpa pengulangan. Berapa di antaranya merupakan bilangan genap?',v,f'Digit terakhir harus salah satu dari {e} digit genap. Isi {k-1} posisi lainnya dari {n-1} digit tersisa secara berurutan: {e}×P({n-1},{k-1}) = {v}.','Pengisian tempat bersyarat',C,'C4',('slots',dict(n=n,k=k,repeat=False,even=True)))
def c_excl():
    n,k=R.randint(10,22),R.randint(3,6); v=comb(n-1,k)
    klub=R.choice(['fotografi','musik','sains','literasi','teater','robotika'])
    return question(f'Klub {klub} terdiri dari {n} orang. Akan dipilih tim beranggotakan {k}, tetapi satu peserta tertentu tidak dapat hadir. Berapa tim yang dapat dibentuk?',v,f'Peserta yang tidak hadir tidak ikut dihitung; kombinasi C({n-1},{k}) = {v}.','Kombinasi',C,'C3')
def c_pairs():
    n=R.randint(8,30);v=comb(n,2)
    acara=R.choice(['futsal','bola basket','catur','badminton','debat','kuis sains','bola voli'])
    return question(f'Dalam turnamen {acara},, {n} tim saling bertanding tepat sekali melawan setiap tim lain. Berapa pertandingan yang dijadwalkan?',v,f'Setiap pertandingan memilih sepasang tim tanpa urutan: C({n},2) = {v}.','Kombinasi',C,'C3')
def c_compare_committees():
    n=R.randint(8,20); k=R.randint(2,5); m=n+R.randint(1,5); s=R.randint(2,5)
    va,vb=comb(n,k),comb(m,s)
    return question(f'Dua rancangan seleksi sedang dinilai: A memilih {k} wakil dari {n} calon, sedangkan B memilih {s} wakil dari {m} calon. Berapa selisih absolut banyak kemungkinan kelompok kedua rancangan?',abs(va-vb),f'A menghasilkan C({n},{k})={va} dan B menghasilkan C({m},{s})={vb}. Selisih = |{va}−{vb}| = {abs(va-vb)}. Evaluasi membandingkan banyak alternatif, bukan jumlah calon saja.','Evaluasi rancangan kombinasi',C,'C5')
def c_compare_codes():
    n=R.randint(5,9); k=R.randint(3,5); v=n**k-perm(n,k)
    return question(f'Pengelola membandingkan dua aturan kode sepanjang {k} karakter dari {n} simbol: kebijakan A membolehkan pengulangan, B melarangnya. Berapa kode tambahan yang tersedia pada kebijakan A?',v,f'Kebijakan A: {n}^{k}={n**k}. Kebijakan B: P({n},{k})={perm(n,k)}. Selisih {v}; pengulangan memperluas ruang kode.','Evaluasi aturan kode',C,'C5',('slots',dict(n=n,k=k,repeat=True)))
def c_compare_groups():
    a,b=R.randint(6,13),R.randint(7,16); k=R.randint(2,5); total=comb(a+b,k); none=comb(b,k)
    return question(f'Panitia membandingkan seluruh tim {k} orang dari {a} peserta program A dan {b} program B, dengan tim yang tidak memuat peserta A. Berapa tim yang harus dikeluarkan agar syarat minimal satu A terpenuhi?',none,f'Tim yang tidak memuat A seluruhnya berasal dari B, yaitu C({b},{k})={none}. Dari {total} tim awal, sisanya memenuhi syarat.','Evaluasi kriteria seleksi',C,'C5')

# PROBABILITY — exact Fraction arithmetic, answers are integer or simplest fraction.
def p_balls():
    a,b=R.randint(2,17),R.randint(3,15);v=F(a,a+b)
    return question(f'Dalam kotak ada {a} kelereng merah dan {b} kelereng biru. Satu kelereng diambil acak. Berapa peluang terambil merah?',v,f'Jumlah benda {a+b}; hasil diinginkan {a}. Peluang = {a}/{a+b} = {fmt(v)}.','Peluang tunggal',P,'C2',('balls',dict(red=a,blue=b)))
def p_complement():
    a,b=R.randint(2,16),R.randint(3,16);v=F(b,a+b)
    return question(f'Kotak memuat {a} bola merah dan {b} bola biru. Jika satu bola diambil, berapa peluang bola yang terambil bukan merah?',v,f'Komplemen merah adalah biru. P(bukan merah) = 1 − {a}/{a+b} = {fmt(v)}.','Komplemen kejadian',P,'C2',('balls',dict(red=a,blue=b)))
def p_numbers():
    n,k=R.randint(12,50),R.randint(2,8);good=n//k;v=F(good,n)
    return question(f'Satu kartu bernomor 1 hingga {n} dipilih secara acak. Berapa peluang nomor kartu habis dibagi {k}?',v,f'Bilangan kelipatan {k} ada floor({n}/{k})={good}, dari {n} kemungkinan. Peluang {good}/{n} = {fmt(v)}.','Ruang sampel',P,'C2',('numbercards',dict(n=n,k=k)))
def p_dice():
    s=R.randint(3,11);good=sum(a+b==s for a in range(1,7) for b in range(1,7));v=F(good,36)
    return question(f'Dua dadu adil bersisi enam dilempar bersamaan. Berapa peluang jumlah mata dadu tepat {s}?',v,f'Ada 36 pasangan hasil sama mungkin; yang berjumlah {s} sebanyak {good}. Peluang = {good}/36 = {fmt(v)}.','Dua dadu',P,'C3',('dice',dict(sum=s)))
def p_coins():
    n,k=R.randint(3,7),None;k=R.randint(1,n-1);v=F(comb(n,k),2**n)
    return question(f'Sebanyak {n} koin seimbang dilempar bersamaan. Berapa peluang muncul tepat {k} sisi gambar?',v,f'C({n},{k})={comb(n,k)} susunan gambar dari total 2^{n}={2**n} hasil. Peluang = {fmt(v)}.','Koin dan kombinasi',P,'C3',('coins',dict(n=n,k=k)))
def p_disjoint():
    a,b,c=R.randint(3,14),R.randint(3,14),R.randint(2,13);v=F(a+b,a+b+c)
    return question(f'Kantong berisi {a} manik merah, {b} biru, dan {c} hijau. Jika diambil satu, berapa peluang memperoleh merah atau biru?',v,f'Kejadian merah dan biru tidak dapat bersamaan pada satu ambilan. P = ({a}+{b})/({a}+{b}+{c}) = {fmt(v)}.','Kejadian saling lepas',P,'C3',('balls',dict(red=a,blue=b,green=c)))
def p_union():
    n=R.randint(35,70); a=R.randint(13,23); b=R.randint(12,23); ab=R.randint(3,min(a,b)-2); n=max(n,a+b-ab+R.randint(0,10)); v=F(a+b-ab,n)
    return question(f'Survei {n} siswa mencatat {a} menyukai olahraga, {b} menyukai musik, dan {ab} menyukai keduanya. Satu siswa dipilih acak. Berapa peluang ia menyukai olahraga atau musik?',v,f'P(A∪B) = ({a}+{b}−{ab})/{n} = {fmt(v)}. Irisan harus dikurangi agar tidak dihitung dua kali.','Gabungan kejadian',P,'C4',('venn',dict(n=n,a=a,b=b,ab=ab)))
def p_both_red():
    a,b=R.randint(4,18),R.randint(4,16);v=F(a*(a-1),(a+b)*(a+b-1))
    return question(f'Kotak berisi {a} bola merah dan {b} bola putih. Diambil dua bola berturut-turut tanpa pengembalian. Berapa peluang keduanya merah?',v,f'P(merah pertama)×P(merah kedua | pertama merah) = {a}/{a+b} × {a-1}/{a+b-1} = {fmt(v)}.','Tanpa pengembalian',P,'C4',('balls',dict(red=a,blue=b)))
def p_mixed():
    a,b=R.randint(3,15),R.randint(4,16);v=F(2*a*b,(a+b)*(a+b-1))
    return question(f'Tersedia {a} bola merah dan {b} bola biru. Dua bola diambil tanpa pengembalian. Berapa peluang memperoleh satu merah dan satu biru, tanpa memperhatikan urutan?',v,f'Dua urutan memenuhi: merah-biru atau biru-merah. P = 2×{a}×{b}/({a+b}×{a+b-1}) = {fmt(v)}.','Peluang dua warna',P,'C4',('balls',dict(red=a,blue=b)))
def p_conditional_draw():
    a,b=R.randint(3,17),R.randint(2,13);v=F(a,a+b-1)
    return question(f'Dalam kotak terdapat {a} bola merah dan {b} biru. Dua bola diambil tanpa pengembalian. Jika diketahui bola pertama biru, berapa peluang bola kedua merah?',v,f'Setelah biru pertama dikeluarkan, tersisa {a+b-1} bola, dan merah masih {a}. Peluang bersyarat = {fmt(v)}.','Peluang bersyarat',P,'C3',('balls',dict(red=a,blue=b)))
def p_two_boxes():
    a,b,c,d=R.randint(2,12),R.randint(3,12),R.randint(2,10),R.randint(3,13);v=F(a*c,(a+b)*(c+d))
    return question(f'Kotak A berisi {a} merah dan {b} biru; Kotak B berisi {c} merah dan {d} biru. Dari masing-masing kotak diambil satu bola secara acak. Berapa peluang keduanya merah?',v,f'Pengambilan dari kotak berbeda saling bebas. P = {a}/{a+b} × {c}/{c+d} = {fmt(v)}.','Kejadian saling bebas',P,'C3',('twobox',dict(a=a,b=b,c=c,d=d)))
def p_table():
    a,b,c,d=[R.randint(4,19) for _ in range(4)]; v=F(a,a+c)
    return question(f'Tabel peserta menunjukkan: perempuan yang ikut klub = {a}, perempuan tidak ikut = {b}, laki-laki yang ikut = {c}, laki-laki tidak ikut = {d}. Jika diketahui peserta yang dipilih adalah anggota klub, berapa peluang ia perempuan?',v,f'Jumlah anggota klub {a+c}, perempuan di klub {a}. P(perempuan | klub) = {a}/{a+c} = {fmt(v)}.','Tabel kontingensi',P,'C4',('table',dict(a=a,b=b,c=c,d=d)))
def p_expected():
    success,total=R.randint(1,8),R.randint(10,20); n=total*R.randint(2,12);v=n*F(success,total)
    return question(f'Sebuah alat diperkirakan berhasil dengan peluang {success}/{total} setiap percobaan. Jika dilakukan {n} percobaan, berapa frekuensi harapan keberhasilan?',v,f'Frekuensi harapan = banyak percobaan × peluang = {n}×{success}/{total} = {fmt(v)}.','Frekuensi harapan',P,'C3',('ratio',dict(success=success,total=total)))
def p_empirical():
    a,b=R.randint(10,90),R.randint(10,90);v=F(a,a+b)
    return question(f'Dari {a+b} percobaan simulasi, suatu kejadian terjadi {a} kali. Berapa frekuensi relatif kejadian tersebut dalam bentuk pecahan?',v,f'Frekuensi relatif = kejadian terjadi / total = {a}/{a+b} = {fmt(v)}.','Peluang empiris',P,'C2',('ratio',dict(success=a,total=a+b)))
def p_with_repl():
    a,b=R.randint(2,13),R.randint(3,15);v=1-F(b*b,(a+b)**2)
    return question(f'Kantong berisi {a} merah dan {b} biru. Satu bola diambil, dikembalikan, lalu diambil lagi. Berapa peluang paling sedikit sekali mendapat merah?',v,f'Gunakan komplemen: peluang tidak mendapat merah = ({b}/{a+b})². Jadi 1 − ({b}/{a+b})² = {fmt(v)}.','Peluang sedikitnya satu',P,'C4',('balls',dict(red=a,blue=b)))
def p_once_repl():
    a,b=R.randint(2,13),R.randint(3,15);v=F(2*a*b,(a+b)**2)
    return question(f'Dari {a} bola merah dan {b} biru diambil satu bola dua kali, selalu dikembalikan. Berapa peluang tepat satu kali mendapat merah?',v,f'Dua urutan: merah-biru atau biru-merah. P = 2×{a}×{b}/({a+b})² = {fmt(v)}.','Peluang tepat satu',P,'C4',('balls',dict(red=a,blue=b)))
def p_without_atleast():
    a,b=R.randint(2,15),R.randint(4,17);v=1-F(b*(b-1),(a+b)*(a+b-1))
    return question(f'Kotak berisi {a} kartu merah dan {b} biru. Dua kartu diambil tanpa pengembalian. Berapa peluang minimal ada satu kartu merah?',v,f'Komplemen minimal satu merah adalah dua biru: 1 − {b}/{a+b}×{b-1}/{a+b-1} = {fmt(v)}.','Komplemen dua kejadian',P,'C4',('balls',dict(red=a,blue=b)))
def p_without_all():
    a,b=R.randint(5,16),R.randint(4,15); k=R.randint(2,3);v=F(comb(a,k),comb(a+b,k))
    return question(f'Dari {a} kupon bertanda A dan {b} kupon bertanda B dipilih {k} kupon sekaligus. Berapa peluang seluruh kupon yang dipilih bertanda A?',v,f'Cara memilih {k} kupon A adalah C({a},{k}); semua cara C({a+b},{k}). P = {fmt(v)}.','Peluang kombinasi',P,'C4',('choices',[('Kupon A',a),('Kupon B',b),('Dipilih',k)]))
def p_section_spinner():
    n=R.randint(6,14); m=R.randint(1,n-1);v=F(m,n)
    return question(f'Sebuah roda putar dibagi menjadi {n} sektor sama besar. Sebanyak {m} sektor berwarna merah. Jika penunjuk berhenti acak dan merata, berapa peluang mendapat merah?',v,f'Semua {n} sektor sama mungkin; yang merah {m}. Peluang = {fmt(v)}.','Ruang sampel setara',P,'C2',('spinner',dict(n=n,m=m)))
def p_circular_neighbors():
    n=R.randint(5,12);v=F(2,n-1)
    return question(f'{n} siswa menempati kursi berbeda di meja bundar secara acak (rotasi dianggap sama). Berapa peluang dua siswa tertentu duduk berdampingan?',v,f'Semua susunan melingkar ({n}-1)!; dua siswa menjadi blok memberi 2×({n}-2)! susunan. Peluang = 2/({n}-1) = {fmt(v)}.','Peluang susunan melingkar',P,'C4',('circle',n))
def p_comparison():
    a,b,c,d=R.randint(2,12),R.randint(3,14),R.randint(2,12),R.randint(3,14)
    x=F(a,a+b);y=F(c,c+d);v=abs(x-y)
    return question(f'Dua permainan menawarkan peluang menang berbeda: A memiliki {a} hadiah dari {a+b} kartu, B memiliki {c} hadiah dari {c+d} kartu. Seberapa besar selisih absolut peluang menang keduanya?',v,f'P(A)={fmt(x)}; P(B)={fmt(y)}. Selisih |P(A)−P(B)| = {fmt(v)}. Untuk membandingkan dua permainan, samakan penyebut atau gunakan pecahan tepat.','Evaluasi peluang permainan',P,'C5',('twobox',dict(a=a,b=b,c=c,d=d)))
def p_fairness():
    n=R.randint(6,20); red=R.randint(1,n-1);blue=n-red;v=F(abs(red-blue),n)
    return question(f'Sebuah roda memiliki {n} sektor sama luas: {red} merah dan {blue} biru. Untuk mengevaluasi keseimbangan dua warna, tentukan selisih absolut peluang merah dan biru.',v,f'P(merah)={red}/{n}; P(biru)={blue}/{n}. Selisih = |{red}−{blue}|/{n} = {fmt(v)}. Selisih nol berarti dua warna berpeluang sama.','Evaluasi keadilan peluang',P,'C5',('spinner',dict(n=n,m=red)))
def p_extra_expected():
    a,b=R.randint(2,11),R.randint(4,13); k=R.randint(2,12);v=k*a
    return question(f'Sebuah penelitian simulasi membandingkan dua alat dengan peluang keberhasilan {a}/{a+b} dan {b}/{a+b}. Pada masing-masing alat dilakukan {k*(a+b)} percobaan. Berapa selisih absolut frekuensi harapan keberhasilannya?',abs(k*(a-b)),f'Harapan alat A={k*(a+b)}×{a}/{a+b}={k*a}; alat B={k*b}. Selisih = {abs(k*(a-b))}.','Evaluasi frekuensi harapan',P,'C5',('twobox',dict(a=a,b=b,c=b,d=a)))
def p_compare_rules():
    a,b=R.randint(4,15),R.randint(4,16); v=F(a*(a-1),(a+b)*(a+b-1)); w=F(a*a,(a+b)**2)
    return question(f'Kotak memuat {a} merah dan {b} biru. Dua bola diambil. Kebijakan A mengembalikan bola pertama, kebijakan B tidak. Berapa selisih absolut peluang mendapat dua merah antara kebijakan A dan B?',abs(v-w),f'Dengan pengembalian: {fmt(w)}. Tanpa pengembalian: {fmt(v)}. Selisih |{fmt(w)}−{fmt(v)}| = {fmt(abs(w-v))}.','Evaluasi aturan pengambilan',P,'C5',('balls',dict(red=a,blue=b)))
def p_compare_teams():
    a,b=R.randint(4,13),R.randint(4,14); k=2; n=a+b
    v=F(comb(a,k),comb(n,k)); w=F(a,n)**k
    return question(f'Dari {a} kartu tipe A dan {b} tipe B dipilih {k} kali. Cara I mengembalikan kartu setiap kali, cara II tanpa pengembalian. Berapa selisih absolut peluang seluruh kartu bertipe A?',abs(v-w),f'Cara I (independen): ({a}/{n})^{k} = {fmt(w)}. Cara II: C({a},{k})/C({n},{k}) = {fmt(v)}. Selisih = {fmt(abs(v-w))}.','Evaluasi rancangan eksperimen',P,'C5',('choices',[('Tipe A',a),('Tipe B',b),('Diambil',k)]))

COUNT=[c_outfit,c_add,c_repeat,c_unique_code,c_roles,c_committee,c_rank,c_circle,c_multiset,c_together,c_apart,c_groups,c_atleast,c_atmost,c_choose_after_roles,c_even_digits,c_excl,c_pairs,c_compare_committees,c_compare_codes,c_compare_groups]
PROB=[p_balls,p_complement,p_numbers,p_dice,p_coins,p_disjoint,p_union,p_both_red,p_mixed,p_conditional_draw,p_two_boxes,p_table,p_expected,p_empirical,p_with_repl,p_once_repl,p_without_atleast,p_without_all,p_section_spinner,p_circular_neighbors,p_comparison,p_fairness,p_extra_expected,p_compare_rules,p_compare_teams]

# Register template cognitive levels; C2=easy, C3=medium, C4/C5=hard.
LEVEL={}
for fn in COUNT+PROB:
    try: LEVEL[fn]=fn().__getitem__('level')
    except Exception as e:raise RuntimeError(fn.__name__) from e
# Force fresh seed after one smoke invocation per generator.
R.seed(20261216)
POOLS={bab:{'mudah':[fn for fn in fns if LEVEL[fn]=='C2'],'sedang':[fn for fn in fns if LEVEL[fn]=='C3'],'sulit':[fn for fn in fns if LEVEL[fn] in ('C4','C5')]} for bab,fns in [(C,COUNT),(P,PROB)]}
for bab,p in POOLS.items():
    assert all(p.values()),(bab,{k:len(v) for k,v in p.items()})

def build_questions():
    questions=[]; stems=set()
    # The bank is proportional: Bab 3 550 (440 PG+110 IS), Bab 4 450 (360 PG+90 IS).
    quotas=[('pg',C,440),('pg',P,360),('isian',C,110),('isian',P,90)]
    for kind,bab,count in quotas:
        easy=int(count*.30);medium=int(count*.50);hard=count-easy-medium
        for difficulty,desired in [('mudah',easy),('sedang',medium),('sulit',hard)]:
            tried=0;made=0
            fns=POOLS[bab][difficulty]
            while made<desired:
                tried+=1
                if tried>250000:raise RuntimeError(f'Cannot generate {kind}/{bab}/{difficulty}; collected {made}/{desired}')
                fn=R.choice(fns);q=fn();txt=q['stem']
                if txt in stems:continue
                f=F(q['answer'])
                if f<0 or (bab==P and q['topic'] not in ('Frekuensi harapan','Evaluasi frekuensi harapan') and f>1):
                    raise AssertionError((fn.__name__,txt,str(f)))
                stems.add(txt);q['kind']=kind;q['difficulty']=difficulty;q['template']=fn.__name__
                questions.append(q);made+=1
    for kind in ('pg','isian'):
        bunch=[q for q in questions if q['kind']==kind]
        R.shuffle(bunch)
        for idx,q in enumerate(bunch,1):
            q['id']=('PG' if kind=='pg' else 'IS')+str(idx).zfill(3)
            if kind=='pg':
                opts=make_options(F(q['answer']),q['bab']==P and q['topic'] not in ('Frekuensi harapan','Evaluasi frekuensi harapan'))
                R.shuffle(opts)
                q['options']=[fmt(x) for x in opts]
                q['correctIndex']=opts.index(F(q['answer']))
            # Keep q['answer'] as the exact key and for independent answer checks.
    return questions

def make_options(correct,prob):
    opts={correct}
    if prob:
        candidate=[1-correct,correct+F(1,12),correct-F(1,12),correct+F(1,6),correct-F(1,6),
            correct+F(1,24),correct-F(1,24),F(correct.numerator,correct.denominator+1),
            F(correct.numerator+1,correct.denominator+1),F(1,2),F(1,3),F(2,3),F(1,4),F(3,4),
            F(correct.denominator-correct.numerator,correct.denominator)]
        for v in candidate:
            if 0<=v<=1:opts.add(v)
            if len(opts)>=6:break
        while len(opts)<5:opts.add(F(R.randint(1,24),24))
    else:
        n=int(correct)
        delta=max(2,round(n*.12))
        offsets=[-delta,delta, -max(1,n//5), max(1,n//5), -1,1, -2,2, -n//2, n, 5,-5]
        for off in offsets:
            val=n+off
            if val>=0:opts.add(F(val))
            if len(opts)>=7:break
        while len(opts)<5:opts.add(F(n+R.randint(1,20)))
    opts.remove(correct)
    # Favor distractors of similar scale, with at least 4 valid wrong answers.
    wrong=list(opts)
    R.shuffle(wrong)
    if prob:
        wrong.sort(key=lambda x:abs(x-correct))
        selection=wrong[:4]
    else:
        # Include diverse but plausible magnitude errors, not only n ± 1.
        wrong.sort(key=lambda x:abs(x-correct))
        near=wrong[:2]
        far=sorted((v for v in wrong if v not in near),key=lambda x:abs(x-correct),reverse=True)[:2]
        selection=near+far
    return [correct]+selection

def render_visual(q,outpath):
    kind,p=q['visual']
    im=Image.new('RGB',(900,380),'#f8faf7');d=ImageDraw.Draw(im)
    green='#103f32'; gold='#d0aa57'; muted='#486759'; red='#cb5147'; blue='#4585b2'; soft='#e4eee6'
    d.rounded_rectangle([15,15,885,365],radius=22,fill='#ffffff',outline='#d5e5d9',width=3)
    d.text((42,34),'ILUSTRASI DATA SOAL',font=font(21,True),fill=green)
    d.line([(40,79),(860,79)],fill='#e2e9e2',width=2)
    def box(x,y,w,h,label,number,color=green):
        d.rounded_rectangle([x,y,x+w,y+h],radius=13,fill=soft,outline='#bfd1c2',width=2)
        d.text((x+14,y+13),str(label),font=font(22,True),fill=color)
        d.text((x+14,y+53),str(number),font=font(44,True),fill=green)
    if kind=='choices':
        items=p[:5];width=min(238,int(760/max(1,len(items))));gap=15;total=len(items)*width+(len(items)-1)*gap;x=(900-total)//2
        for name,val in items:box(x,125,width,132,name,val);x+=width+gap
    elif kind in ('balls','twobox'):
        sets=[p] if kind=='balls' else [{'red':p['a'],'blue':p['b']},{'red':p['c'],'blue':p['d']}]
        for z,group in enumerate(sets):
            x0=45+z*430
            d.text((x0,103),f'Kotak {z+1}' if len(sets)>1 else 'Komposisi kotak',font=font(23,True),fill=green)
            y=152
            colors=[('Merah',group.get('red',0),red),('Biru',group.get('blue',0),blue),('Hijau',group.get('green',0),'#3b9366')]
            for name,num,col in colors:
                if num==0:continue
                d.ellipse([x0,y,x0+45,y+45],fill=col,outline=green,width=1)
                d.text((x0+58,y+3),f'{name}: {num}',font=font(26,True),fill=green);y+=62
    elif kind=='spinner':
        from math import pi,cos,sin
        n,m=p['n'],p['m'];cx,cy,r=238,220,113
        for i in range(n):
            start=-90+360*i/n;end=-90+360*(i+1)/n
            d.pieslice([cx-r,cy-r,cx+r,cy+r],start,end,fill=red if i<m else blue,outline='#ffffff',width=2)
        d.ellipse([cx-8,cy-8,cx+8,cy+8],fill='#ffffff',outline=green,width=2)
        d.text((425,157),f'{n} sektor sama luas',font=font(28,True),fill=green)
        d.text((425,215),f'Merah: {m}',font=font(26),fill=red)
        d.text((425,261),f'Biru: {n-m}',font=font(26),fill=blue)
    elif kind=='circle':
        from math import pi,cos,sin
        n=p;cx,cy=325,224;r=106
        d.ellipse([cx-65,cy-65,cx+65,cy+65],fill=soft,outline='#d0dfd2',width=2)
        for i in range(n):
            x=cx+r*cos(2*pi*i/n);y=cy+r*sin(2*pi*i/n)
            d.ellipse([x-20,y-20,x+20,y+20],fill=green)
            d.text((x-7,y-13),str(i+1),font=font(19,True),fill='white')
        d.text((565,165),f'{n} peserta',font=font(27,True),fill=green)
        d.text((565,210),'Meja melingkar',font=font(23),fill=muted)
        d.text((565,255),'Rotasi dihitung sama',font=font(20),fill=muted)
    elif kind=='slots':
        n,k=p['n'],p['k'];w=64;gap=13; x=(900-(k*w+(k-1)*gap))//2
        for j in range(k):
            d.rounded_rectangle([x+j*(w+gap),155,x+j*(w+gap)+w,235],radius=8,fill=soft,outline=green,width=3)
            d.text((x+j*(w+gap)+21,177),'?',font=font(29,True),fill=green)
        d.text((255,275),f'{n} simbol; {k} tempat',font=font(26,True),fill=green)
    elif kind=='colored':
        colors=[(red,p['red']),(blue,p['blue']),('#3b9366',p['green'])];nodes=[c for c,n in colors for _ in range(n)]
        x0=55
        for i,col in enumerate(nodes):
            if i>=13:break
            x=x0+i*62
            d.ellipse([x,162,x+43,205],fill=col,outline='#ffffff',width=2)
        y=264
        d.text((55,y),f"Merah {p['red']}   Biru {p['blue']}   Hijau {p['green']}",font=font(24,True),fill=green)
    elif kind=='table':
        a,b,c,e=p['a'],p['b'],p['c'],p['d']
        rows=[['', 'Ikut klub','Tidak ikut'],['Perempuan',str(a),str(b)],['Laki-laki',str(c),str(e)]]
        for ri,row in enumerate(rows):
            for ci,t in enumerate(row):
                x=90+ci*240;y=115+ri*66
                d.rounded_rectangle([x,y,x+230,y+60],radius=6,fill=soft if ri==0 or ci==0 else '#ffffff',outline='#bbd2c3',width=2)
                d.text((x+12,y+17),t,font=font(20,ri==0 or ci==0),fill=green)
    elif kind=='venn':
        a,b,ab=p['a'],p['b'],p['ab'];n=p['n']
        d.ellipse([188,135,470,320],outline=green,width=7);d.ellipse([365,135,647,320],outline=gold,width=7)
        d.text((268,221),str(a-ab),font=font(32,True),fill=green)
        d.text((400,221),str(ab),font=font(32,True),fill=green)
        d.text((560,221),str(b-ab),font=font(32,True),fill=green)
        d.text((700,227),str(n-(a+b-ab)),font=font(30,True),fill=green)
        d.text((708,268),'di luar',font=font(18),fill=muted)
    elif kind=='ratio':
        a,b=p['success'],p['total'];x,y=92,151;w=720
        d.rounded_rectangle([x,y,x+w,y+53],radius=12,fill='#d5e6f2')
        d.rounded_rectangle([x,y,x+int(w*a/b),y+53],radius=12,fill=green)
        d.text((92,235),f'Kejadian: {a} dari {b}',font=font(30,True),fill=green)
    elif kind=='coins':
        n,k=p['n'],p['k'];r=25; gap=100;x=140
        for i in range(n):
            d.ellipse([x+i*gap,175,x+i*gap+62,237],fill=gold,outline=green,width=2)
            d.text((x+i*gap+21,190),'?',font=font(29,True),fill=green)
        d.text((180,270),f'{n} koin dilempar bersamaan',font=font(24),fill=green)
    elif kind=='dice':
        d.text((110,113),'Dua dadu bersisi enam',font=font(30,True),fill=green)
        for j in range(6):
            x=130+110*j
            d.rounded_rectangle([x,205,x+65,270],radius=10,fill=soft,outline=green,width=2)
            d.text((x+25,215),str(j+1),font=font(27,True),fill=green)
        d.text((165,303),'Seluruh 36 pasangan sama mungkin',font=font(21),fill=muted)
    elif kind=='numbercards':
        n,k=p['n'],p['k']; vals=list(range(1,min(n,10)+1))
        for i,v in enumerate(vals):
            x=40+i*81
            d.rounded_rectangle([x,161,x+68,244],radius=8,fill=soft,outline=green,width=2)
            d.text((x+18,177),str(v),font=font(28,True),fill=green)
        d.text((165,285),f'Nomor 1 s.d. {n} · faktor {k}',font=font(24),fill=green)
    else:raise ValueError(kind)
    im.save(outpath,format='PNG',optimize=True)

if __name__=='__main__':
    data=build_questions()
    # Preserve PG and isian order in JSON; PG and IS numbering are stable.
    data.sort(key=lambda q:(q['kind']!='pg',int(q['id'][2:])))
    for kind,desired in [('pg',120),('isian',40)]:
        eligible=[q for q in data if q['kind']==kind and q['visual']]
        R.shuffle(eligible)
        assert len(eligible)>=desired,(kind,len(eligible))
        for q in eligible[:desired]:
            fn=f"assets/{q['id'].lower()}.png"
            render_visual(q,ROOT/fn)
            q['image']=fn
    for q in data:
        del q['visual'];del q['template']
    (ROOT/'bank.json').write_text(json.dumps({'metadata':{'title':'Prediksi SAS Genap Matematika Umum XII',
        'author':'Pendamping Akademik','edition':'2026-12-16','source_type':'Original questions inspired by topic patterns, not copies',
        'count_pg':800,'count_isian':200,'scope':['Kaidah Pencacahan','Peluang'],
        'image_pg':120,'image_isian':40},'questions':data},ensure_ascii=False,separators=(',',':')),'utf-8')
    counts=Counter((q['kind'],q['bab'],q['difficulty']) for q in data)
    print('Created',len(data),'questions:',dict(Counter(q['kind'] for q in data)),'images',sum(bool(q.get('image')) for q in data))
    print('Levels',dict(Counter(q['level'] for q in data)))
    print('Chapters',dict(Counter(q['bab'] for q in data)))
    print('Distribution',dict(counts))
