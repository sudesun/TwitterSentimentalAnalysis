import tweepy
import pandas as pd

# 1. Bearer Token'ınızı BURAYA YAPISTIRIN
BEARER_TOKEN = ""

# 2. Aramak istediğiniz anahtar kelimeyi ve filtreleri buraya yazın
search_query = "ekonomi"

# 3. Çekmek istediğiniz maksimum tweet sayısı (API v2'de maksimum 100 olabilir)
max_results = 35

# 4. Kaydedilecek dosya adı
output_file = "tweets_" + search_query.replace(" ", "_") + ".csv"

# Tweepy Client nesnesini Bearer Token ile oluşturma (API v2 için)
try:
    client = tweepy.Client(BEARER_TOKEN)
except Exception as e:
    print(f"HATA: Tweepy Client oluşturulamadı. Bearer Token'ınızı kontrol edin. Hata: {e}")
    exit()

# Tweetleri çekme (Son 7 günlük veriyi çeker: search_recent_tweets)
try:
    response = client.search_recent_tweets(
        query=search_query,
        max_results=max_results,
        tweet_fields=['created_at', 'public_metrics', 'lang'] # Hangi alanları istediğinizi belirtin
    )
except tweepy.errors.Forbidden as e:
    print("HATA: API erişim izni yok veya Bearer Token yanlış/geçersiz. Token'ınızı ve API erişim haklarınızı kontrol edin.")
    print(e)
    exit()
except Exception as e:
    print(f"Bilinmeyen bir hata oluştu: {e}")
    exit()

# Verileri işleme
tweets_list = []

# API'den gelen verinin 'data' kısmını kontrol et
if response.data:
    for tweet in response.data:
        tweets_list.append([
            tweet.id,
            tweet.text,
            tweet.created_at,
            tweet.lang,
            tweet.public_metrics['retweet_count'],
            tweet.public_metrics['like_count'],
        ])

# DataFrame oluşturma
tweet_df = pd.DataFrame(tweets_list, columns=[
    'Tweet_ID',
    'Tweet_Metni',
    'Tarih',
    'Dil',
    'Retweet_Sayisi',
    'Begenme_Sayisi'
])

# CSV dosyasına kaydetme
tweet_df.to_csv(output_file, index=False, encoding='utf-8-sig')

print("-" * 50)
print(f"Arama Sorgusu: '{search_query}'")
print(f"Toplam {len(tweet_df)} tweet çekildi.")
print(f"Veriler '{output_file}' dosyasına kaydedildi.")
print("-" * 50)
print(tweet_df.head())