import pandas as pd
import re

# Veri Yükleme

# CSV dosyasını yüklüyoruz.
# 'encoding' ile Türkçe karakterleri düzeltme ve 'dtype' ile ID sütununu string
try:
    df = pd.read_csv('tweets_ekonomi.csv', encoding='utf-8', dtype={'Tweet_ID': str})
except UnicodeDecodeError:
    # Eğer 'utf-8' ile hata verirse, Excel uyumlu 'utf-8-sig' deneriz
    df = pd.read_csv('tweets_ekonomi.csv', encoding='utf-8-sig', dtype={'Tweet_ID': str})
except FileNotFoundError:
    print("HATA: 'tweets.csv' dosyası bulunamadı. Dosya adını kontrol edin.")
    exit()

# Kolon isimlerinde olası boşlukları temizleme
df.columns = df.columns.str.strip()

# NaN (boş) metin değerlerini boş string ile değiştirme
df['Tweet_Metni'].fillna('', inplace=True)
print(f"Başlangıçta çekilen tweet sayısı: {len(df)}")


# Tarih sütununu datetime tipine çevirme
df['Tarih'] = pd.to_datetime(df['Tarih'], utc=True)

# 2025 Son Çeyrek filtresi
start_date = '2025-10-01'
end_date = '2025-12-31'
df_filtered = df[(df['Tarih'] >= start_date) & (df['Tarih'] <= end_date)]

# Sadece Türkçe tweetler
df_filtered = df_filtered[df_filtered['Dil'] == 'tr'].copy()

print(f"Zaman ve dil filtresi sonrası kalan tweet sayısı: {len(df_filtered)}")


#NLP Preprocessing

def clean_tweet_text(text):
    # 1. RT (Retweet) ifadelerini kaldırma
    text = re.sub(r'RT @\w+:', '', text)

    # 2. Kullanıcı adlarını (@mention) kaldırma
    text = re.sub(r'@\w+', '', text)

    # 3. URL/Linkleri kaldırma
    text = re.sub(r'https?://\S+|www\.\S+', '', text)

    # 4. Hashtag işaretini (#) kaldırma (Kelimeyi bırak, duygu analizi için önemli olabilir)
    text = re.sub(r'#', '', text)

    # 5. Birden fazla boşluğu tek boşluğa düşürme
    text = re.sub(r'\s+', ' ', text).strip()

    # 6. Tüm metni küçük harfe çevirme (Duygu analizi modelleri için genel kural)
    text = text.lower()

    # emoji'leri şimdilik bırakıyoruz.

    return text


# Temizleme fonksiyonunu metin sütununa uygulama
df_filtered['Temiz_Metin'] = df_filtered['Tweet_Metni'].apply(clean_tweet_text)

# Temizleme sonrası metni çok kısa kalan tweetleri kaldırma
df_filtered = df_filtered[df_filtered['Temiz_Metin'].str.len() > 10]
print(f"Metin temizliği sonrası kalan tweet sayısı: {len(df_filtered)}")

# Deduplication

deduplicated_initial_count = len(df_filtered)

# 'Temiz_Metin' sütununda tamamen aynı olan satırları ilkini tutarak kaldırıyoruz.
df_final = df_filtered.drop_duplicates(subset=['Temiz_Metin'], keep='first')

deduplicated_final_count = len(df_final)

print(f"Tekrarlanan (aynı metne sahip) kayıt sayısı: {deduplicated_initial_count - deduplicated_final_count}")
print(f"Tekrarlayanlar çıkarıldıktan sonra kalan benzersiz kayıt sayısı: {deduplicated_final_count}")


# Duygu analizi için kullanacağımız sütunları seçme
df_final = df_final[['Tweet_ID', 'Tarih', 'Temiz_Metin', 'Retweet_Sayisi', 'Begenme_Sayisi']].copy()

# Temizlenmiş veriyi yeni bir CSV dosyasına kaydetme
df_final.to_csv('tweets_ekonomi_cleaned.csv', index=False, encoding='utf-8-sig')

print("\n---------------------------------------------------")
print("Ön işleme tamamlandı!")
print(f"Kalan ve analize hazır kayıt sayısı: {len(df_final)}")
print("Temizlenmiş veri kaydedildi.")
print("Verinin ilk 5 satırı:")
print(df_final.head())
print("---------------------------------------------------")