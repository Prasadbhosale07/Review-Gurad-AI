"""
Fake Review Detection - Improved ML Training Script
Larger dataset + better features = higher accuracy
"""

import pickle
import re
import string
import nltk
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.pipeline import Pipeline

nltk.download('stopwords', quiet=True)
from nltk.corpus import stopwords

# ──────────────────────────────────────────────
# EXPANDED DATASET (1 = Fake, 0 = Genuine)
# ──────────────────────────────────────────────

fake_reviews = [
    "This product is absolutely amazing! Best purchase ever! 5 stars!!!",
    "WOW WOW WOW. I can't believe how perfect this is. BUY IT NOW!!!",
    "BEST PRODUCT EVER. Everyone should buy this immediately. AMAZING.",
    "I received this for free in exchange for an honest review. It's perfect!!!",
    "This is the greatest thing I have ever bought in my entire life!!!",
    "Outstanding! Superb! Magnificent! Can't stop using it! Buy buy buy!",
    "Perfect perfect perfect. No flaws at all. 100% perfect. I recommend to everyone!",
    "This changed my life. I love it so much I bought 10 of them.",
    "Absolutely flawless. Zero complaints. Better than any competitor ever.",
    "Amazing quality amazing price amazing service. Everything is amazing!",
    "I got this as a gift and it's the best gift I've ever received ever!",
    "Five stars. Five stars. Five stars. Must buy. Do not hesitate.",
    "Incredible product. Blew my mind. Will recommend to all my friends.",
    "This is unbelievably good. I have never seen anything like this before.",
    "Best. Product. Ever. Period. No other words needed. Just buy it.",
    "Got this for free to review but I would pay any price for this gem!",
    "Absolutely love it!! Can't live without it! You need this in your life!",
    "Zero defects, 100% perfect, totally flawless, utterly wonderful product!",
    "Life-changing product! My family loves it! My friends love it! We all love it!",
    "This product cured all my problems instantly. Completely transformed my life.",
    "I never write reviews but this forced me to write one. AMAZING BUY!",
    "Exceeded expectations by 1000%. Simply the best on the market today!",
    "I buy a lot of things online, nothing compares to this. Nothing. Ever.",
    "This is PERFECT. Every single thing about it is flawless and wonderful.",
    "Delivered on time and works great. No issues at all. Perfect seller!",
    "Sponsored review: This item is 100% the best item I've ever tried!",
    "Bought 5 of them to give as gifts. Everyone will love this!",
    "This is the most amazing thing I have ever seen in my entire life!!!",
    "MUST BUY! MUST BUY! MUST BUY! Don't wait! You won't regret it!",
    "I was selected to review this product and it is absolutely wonderful!!!",
    "Best seller best product best price best quality best experience EVER!!",
    "Can't believe how FANTASTIC this is! Sharing with everyone I know!!!",
    "Game changer. Revolution. Innovation. Nothing comes close. 5 stars!!!",
    "I wasted money on other brands for years. THIS is what I needed!!!",
    "Unreal quality. Unreal price. Unreal experience. Highly highly recommend!",
    "This product should win awards. Hands down the best thing I ever bought.",
    "I am OBSESSED with this product. Tell everyone. Buy it. Love it.",
    "Tested many products in this category. None even come close to this!!!",
    "My husband loves it. My kids love it. My dog loves it. We all love it!",
    "10 out of 10. Would buy again. Would recommend. Would gift to everyone.",
    "Phenomenal product. Exceptional quality. Outstanding value. Must purchase!",
    "I cried when I received this. So beautiful. So perfect. So amazing!!!",
    "This is a blessing. I thank God every day for this incredible product.",
    "Warning: Once you try this you will never go back to anything else EVER!",
    "This product deserves 10 stars not just 5. Absolutely beyond perfection.",
    "Lost 20 pounds using this product in just 2 weeks! Miracle product!!!",
    "Made me feel 10 years younger! Everyone is asking what my secret is!",
    "Cured my back pain after just one use! Doctor approved! Amazing results!",
    "This supplement changed everything for me! Results were instant! WOW!!!",
    "I make $500 a day using this amazing product! Life changed forever!!!",
]

genuine_reviews = [
    "The product arrived in good condition. Works as described. Decent quality.",
    "I've been using this for 3 months. It does exactly what it says on the box.",
    "Pretty good value for the price. Not perfect, but does the job well enough.",
    "Shipping was slow but the product itself is solid. Would order again.",
    "Has some minor issues with the packaging but the item itself works fine.",
    "I bought this to replace my old one. Similar quality, fair price.",
    "Used this for two weeks now. It's reliable and gets the job done.",
    "The instructions could be clearer, but once set up it works perfectly.",
    "Good product overall. My only complaint is it could be a bit more durable.",
    "Does what it's supposed to do. Nothing extraordinary, but solid quality.",
    "I was skeptical at first, but after using it for a month I'm satisfied.",
    "It's a decent product at a reasonable price point. Not luxury, not trash.",
    "Works well for the most part. Stopped working after 6 months though.",
    "I returned my first unit (defective) but the replacement worked perfectly.",
    "The color is slightly different from the photos, but the function is good.",
    "Been using this daily for 2 months. No complaints about performance.",
    "Setup took a bit of time but the end result is worth the effort.",
    "I've had better products but also worse. This one is somewhere in the middle.",
    "It does the job but I wish the build quality was a bit more premium.",
    "Ordered twice now. Both times arrived on time and in good condition.",
    "Good for the price. Don't expect top-tier quality but it works.",
    "The product has a slight smell when first opened, but it fades after a week.",
    "I use this every day. It's held up well over the past few months.",
    "After comparing with other options, I chose this. No regrets so far.",
    "The customer service was helpful when I had a question about setup.",
    "Not perfect but it solves my problem. I'll probably buy again next year.",
    "Battery life is okay, not great. Lasts about a day with moderate use.",
    "Compact and lightweight. Easy to carry around. Does what I need it to do.",
    "My first purchase from this seller. Impressed by the packaging and quality.",
    "I've tested many similar products. This one ranks in the top half easily.",
    "Took about 10 days to arrive. The product works as expected.",
    "Build quality feels a bit cheap but functions correctly for the price paid.",
    "I use it occasionally, not daily. Works fine when needed.",
    "Had a small defect but customer service resolved it quickly.",
    "Read mixed reviews before buying. Happy with my decision to try it.",
    "The size is slightly smaller than I expected but still fits the purpose.",
    "Third week of using this. Still working fine, no issues to report.",
    "Bought for my office. Colleagues find it useful too.",
    "One star off because the cable that came with it is very short.",
    "Overall happy with the purchase. Would give 4 out of 5 stars.",
    "It does exactly what the description says. No more, no less.",
    "Good packaging. Product was well protected during shipping.",
    "I compared this with three other brands. This offered the best value.",
    "The manual is confusing but YouTube tutorials helped me figure it out.",
    "Replaced my 5-year-old model with this. Noticeable improvement.",
    "Works great in warm weather. Haven't tested it in cold yet.",
    "A solid basic product. Good if you don't need advanced features.",
    "Returned it once due to a cosmetic issue. Second unit was fine.",
    "Nothing special but reliable. Has been working for 4 months without issues.",
    "Price went up since I first bought it. Still worth it at current price.",
]

reviews = fake_reviews + genuine_reviews
labels  = [1] * len(fake_reviews) + [0] * len(genuine_reviews)

# ──────────────────────────────────────────────
# PREPROCESSING
# ──────────────────────────────────────────────

stop_words = set(stopwords.words('english'))

def preprocess(text):
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\s+', ' ', text).strip()
    words = [w for w in text.split() if w not in stop_words]
    return ' '.join(words)

processed = [preprocess(r) for r in reviews]

# ──────────────────────────────────────────────
# VECTORIZER — improved settings
# ──────────────────────────────────────────────

vectorizer = TfidfVectorizer(
    max_features=8000,
    ngram_range=(1, 3),      # unigrams, bigrams, trigrams
    min_df=1,
    sublinear_tf=True,       # dampens extremely frequent terms
    analyzer='word',
)

X = vectorizer.fit_transform(processed)
y = np.array(labels)

# ──────────────────────────────────────────────
# TRAIN / TEST SPLIT
# ──────────────────────────────────────────────

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ──────────────────────────────────────────────
# MODEL — tuned Logistic Regression
# ──────────────────────────────────────────────

model = LogisticRegression(
    C=2.0,
    max_iter=2000,
    random_state=42,
    class_weight='balanced',
    solver='lbfgs',
)
model.fit(X_train, y_train)

# ──────────────────────────────────────────────
# EVALUATION
# ──────────────────────────────────────────────

y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"\n✅ Model Accuracy: {acc * 100:.2f}%")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Genuine', 'Fake']))

# ──────────────────────────────────────────────
# SAVE
# ──────────────────────────────────────────────

with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)

with open('vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

print("✅ model.pkl saved")
print("✅ vectorizer.pkl saved")
print("\n🎉 Training complete! Restart Flask now.")