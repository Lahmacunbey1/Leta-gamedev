# Kullanım rehberi

[README](README.md) · [English](TUTORIAL.md) · **Türkçe**

Kod bilmen gerekmez. Biliyorsan 5. ve 6. bölümler sana göre. Skill'in içi İngilizcedir ama Claude'a Türkçe yazabilirsin, sana Türkçe cevap verir.

## 1. Kur ve dene

**Claude (web, masaüstü)**

1. [`game-dev.zip`](dist/game-dev.zip) dosyasını indir.
2. Claude'da **Customize → Skills** bölümünü aç, **+** düğmesine bas, **Create skill → Upload a skill** de ve zip'i seç.
3. Skill çalışmıyorsa **Settings → Capabilities** altında kod çalıştırma ve dosya oluşturmayı aç.

Menü adları zamanla değişebilir, güncel hâli [yardım sayfasında](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

**Claude Code**

```bash
git clone https://github.com/Lahmacunbey1/Leta-gamedev.git
mkdir -p ~/.claude/skills
cp -r Leta-gamedev/game-dev ~/.claude/skills/
```

Sonra **yeni** bir sohbet açıp şunu yaz:

> game-dev skill'inde hangi dosyalar var?

Claude rehberleri, betikleri ve insan modelini sayıyorsa kurulum tamamdır.

## 2. İlk istek

Tek cümle yeter, ama üç bilgi sonucu çok iyileştirir: **kim, hangi his, nerede çalışacak**.

| Zayıf | Güçlü |
| --- | --- |
| Koşan karakter yap | Son otobüse yetişmeye çalışan bir kurye yap. Telaşlı ve ağır, sırtında zıplayan bir çanta. Telefonda yan tutup oynayacağım |
| Kapı yap | Uzay istasyonuna kalın bir yük kapısı. İçerideki havayı tuttuğu hissedilsin |
| Kılıç oyunu yap | Bir şövalye, bir talim kuklası. Her biri öncekinden ağır hissedilen üç vuruş |

Küçük ama bitmiş iş, büyük ama kaba işten iyidir: önce tek karakter ya da tek hareket iste, sonra büyüt.

![Başlangıç noktası olan hareket](docs/images/controller-run-jump.png)

## 3. Kolay yoldan geri bildirim

Ne hissettiğini söyle, sebebini bilmen gerekmez.

| Sen dersin | Claude'un baktığı yer |
| --- | --- |
| "Ayağı kayıyor" | Klibin hızı ile oyundaki hız, ayak kilidi |
| "Eli vücuda giriyor" | Kolun salınım açıları, gövdeye ve giysiye göre ölçülür |
| "Koşu hissedilmiyor" | Öne yatış, her adımda çöküş, zemin, kamera |
| "Sade kalmış" | Boş yüzeyler, katlar, birleşim yerleri |
| "Takılıyor" | Tek tük uzun kareler, yükleme, gölgelendirici |
| "Hepsi birbirine benziyor" | Nesnelerin arkasında fikir olmaması |

Bu gerçek bir örnek. Geri bildirim "eller vücudun içine giriyor" idi; kol ölçüldü, 10 cm içeride çıktı ve kökünden düzeltildi (solda önce, sağda sonra):

![Önce ve sonra](docs/images/before-after.png)

## 4. İşe yarayan cümleler

- "Teslim etmeden önden, yandan, arkadan ve üstten göster."
- "Önce efektleri kapat, hareket tek başına iyi mi göreyim."
- "Bana birer cümleyle üç farklı yön öner, ben seçeyim."
- "Gördüğün üç kusuru yaz ve düzelt."
- "Neyi denemedin?"

## 5. Hazır hareket paketi

`game-dev/assets/human.glb` içinde 16 klip var, ticari işte kullanılabilir (CC0):

![Klipler](docs/images/clips.png)

three.js ile:

```js
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Character } from './character.js';

const hero = new Character(THREE, await new GLTFLoader().loadAsync('human.glb'));
scene.add(hero.root);
hero.onEvent = (name, pos, power) => { /* 'step' adım, 'jump' zıplama, 'land' iniş, 'done' bitti */ };

// her kare: x ve z istenen yön, boyu 0 ile 1 arası
hero.update(dt, { x, z, run: true, jump: false });

// tek seferlik hareket
hero.play('Punch_Cross');
```

Godot, Unity, Unreal ve Blender'da aynı GLB'yi içe aktar; kurulumu [animasyon kaynakları](game-dev/references/animation-sources.md) dosyasında (İngilizce).

## 6. Klipleri kendin ölçmek

Klibin adı yanıltabilir: ölçtüğümüz bir "Jog" 5,9 m/sn hızda dakikada yalnız 128 adım atıyordu, yavaşlatınca ay yürüyüşüne dönüyordu. Önce ölç (Python ve `numpy` ister):

```bash
cd game-dev
python3 scripts/clip_inspect.py assets/human.glb Walk_Loop Sprint_Loop
```

![Çıktı](docs/images/clip-inspect.png)

- **grnd m/s**: karakteri bu hızda yürüt, yoksa ayağı kayar.
- **gap°**: 2'den büyükse döngünün dikişi görünür.
- **lands / lifts**: ayağın basıp kalktığı anlar; adım sesi ve tozu buraya bağla.

Büyük bir paketten yalnız gerekeni almak için:

```bash
python3 scripts/clip_extract.py buyuk_paket.glb benim.glb Idle_Loop Walk_Loop --no-images
```

## 7. Sorun çıkarsa

- **Skill devreye girmiyor:** "game-dev skill'ini kullan" yaz ve kurduktan sonra yeni sohbet aç.
- **Yükleme reddediliyor:** zip'i olduğu gibi yükle; içindeki klasörün adı `game-dev` kalmalı.
- **Mixamo klibi istiyorsun:** kendi Adobe hesabınla indirip sohbete ekle. Ham dosyaları herkese açık depoya koyma.
- **Oyunu satacaksın:** her lisansı kontrol et. LAFAN1 ve Bandai Namco hareket verileri ticari kullanıma kapalı.
