import os
import pandas as pd
import random
from datetime import datetime, timedelta

# Create dataset directory if it doesn't exist
os.makedirs('dataset', exist_ok=True)

# Word pools for generating synthetic text
fake_subjects = ["politics", "Government Scandals", "Secret Space Programs", "Hollywood Secrets"]
true_subjects = ["politics", "worldnews", "tech", "business"]

fake_titles = [
    "SHOCKING! {person} Secrets Revealed to the Public!",
    "BREAKING: {organization} Caught in Secret Deal with Foreign Power!",
    "MUST WATCH: The Truth About {topic} They Don't Want You to Know!",
    "CONSPIRACY EXPOSED: {organization} has been lying about {topic} for decades!",
    "SCANDAL: Famous {person} spotted at secret underground meeting!",
    "Is this the end? {topic} threat is 100 times worse than they claimed!",
    "TRUTH REVEALED: New evidence proves {person} was behind the cover-up!",
    "PROOF: {organization} is using {topic} to control the citizens!",
    "WOW! You won't believe what {person} just said about the new policy!",
    "The secret agenda of {organization} regarding {topic} has leaked!"
]

true_titles = [
    "{person} announces new initiative to address {topic} concerns",
    "Government spokesperson clarifies position on {topic} legislation",
    "{organization} reports strong economic growth in latest quarterly review",
    "New study by {organization} highlights impact of {topic} on public infrastructure",
    "{person} meets with world leaders to discuss {topic} partnership",
    "Parliament passes bill regulating {topic} developments",
    "Officials confirm agreement between {organization} and international trade partners",
    "{person} delivers keynote address on the future of {topic} at annual summit",
    "Local administration implements new guidelines for {topic} management",
    "Analysts predict positive outcomes for {organization}'s new {topic} strategy"
]

people = ["President John Doe", "Senator Smith", "CEO Jane Williams", "Governor Thomas", "Minister Patel", "Tech Mogul Elon", "Director Davis"]
organizations = ["The Federal Reserve", "The Department of Energy", "Global Trade Alliance", "The National Science Council", "International Health Coalition", "National Aviation Board"]
topics = ["renewable energy", "AI automation", "tax reforms", "public healthcare", "cybersecurity protocols", "agricultural subsidies", "monetary policy"]

fake_buzzwords = ["shocking", "conspiracy", "unbelievable", "secret", "exposed", "truth", "scandal", "hidden agenda", "aliens", "cover-up", "cabal", "deep state", "crisis", "miracle", "magical"]
true_buzzwords = ["announced", "reported", "established", "according to reports", "official statement", "legislative action", "representatives confirmed", "economic growth", "policy guidelines", "implementation plan", "fiscal budget"]

def generate_article(is_fake=True):
    person = random.choice(people)
    org = random.choice(organizations)
    topic = random.choice(topics)
    
    if is_fake:
        title = random.choice(fake_titles).format(person=person, organization=org, topic=topic)
        subject = random.choice(fake_subjects)
        
        # Build fake text
        paragraphs = []
        for _ in range(random.randint(2, 4)):
            words = []
            for _ in range(random.randint(40, 80)):
                if random.random() < 0.2:
                    words.append(random.choice(fake_buzzwords).upper())
                else:
                    words.append(random.choice(["the", "and", "a", "of", "to", "in", "is", "that", "it", "he", "was", "for", "on", "are", "as", "with", "his", "they", "i", "at", "be", "this", "have", "from", "or", "one", "had", "by", "word", "but", "not", "what", "all", "were", "we", "when", "your", "can", "said", "there", "use", "an", "each", "which", "she", "do", "how", "their", "if", "will", "up", "other", "about", "out", "many", "then", "them", "these", "so", "some", "her", "would", "make", "like", "him", "into", "time", "has", "look", "two", "more", "write", "go", "see", "number", "no", "way", "could", "people", "my", "than", "first", "water", "been", "call", "who", "oil", "its", "now", "find", "long", "down", "day", "did", "get", "come", "made", "may", "part"]))
            paragraphs.append(" ".join(words))
        text = "\n\n".join(paragraphs)
    else:
        title = random.choice(true_titles).format(person=person, organization=org, topic=topic)
        subject = random.choice(true_subjects)
        
        # Build real text
        paragraphs = []
        for _ in range(random.randint(3, 5)):
            words = []
            for _ in range(random.randint(50, 100)):
                if random.random() < 0.15:
                    words.append(random.choice(true_buzzwords))
                else:
                    words.append(random.choice(["the", "and", "a", "of", "to", "in", "is", "that", "it", "he", "was", "for", "on", "are", "as", "with", "his", "they", "i", "at", "be", "this", "have", "from", "or", "one", "had", "by", "word", "but", "not", "what", "all", "were", "we", "when", "your", "can", "said", "there", "use", "an", "each", "which", "she", "do", "how", "their", "if", "will", "up", "other", "about", "out", "many", "then", "them", "these", "so", "some", "her", "would", "make", "like", "him", "into", "time", "has", "look", "two", "more", "write", "go", "see", "number", "no", "way", "could", "people", "my", "than", "first", "water", "been", "call", "who", "oil", "its", "now", "find", "long", "down", "day", "did", "get", "come", "made", "may", "part"]))
            paragraphs.append(" ".join(words))
        text = f"According to officials, {person} spoke on {topic} at a press conference. " + "\n\n".join(paragraphs)
        
    # Generate random date in last 2 years
    date_offset = random.randint(0, 730)
    article_date = datetime.now() - timedelta(days=date_offset)
    date_str = article_date.strftime("%B %d, %Y")
    
    return {
        "title": title,
        "text": text,
        "subject": subject,
        "date": date_str
    }

def main():
    print("Generating synthetic news dataset...")
    
    num_articles = 500  # 500 fake, 500 real
    
    fake_list = [generate_article(is_fake=True) for _ in range(num_articles)]
    true_list = [generate_article(is_fake=False) for _ in range(num_articles)]
    
    df_fake = pd.DataFrame(fake_list)
    df_true = pd.DataFrame(true_list)
    
    df_fake.to_csv('dataset/Fake.csv', index=False)
    df_true.to_csv('dataset/True.csv', index=False)
    
    print(f"Dataset generated successfully! Created {num_articles} Fake and {num_articles} True news articles.")

if __name__ == "__main__":
    main()
