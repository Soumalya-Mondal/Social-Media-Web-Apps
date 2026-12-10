
from faker import Faker
import random

fake = Faker()

def generate_social_post():

    # Generate 20-word title
    title = " ".join(fake.words(nb=20)).capitalize()

    # Generate 3-5 paragraphs
    paragraphs = []

    for _ in range(random.randint(3, 5)):
        word_count = random.randint(50, 100)

        words = fake.words(nb=word_count)
        paragraph = " ".join(words).capitalize() + "."

        paragraphs.append(paragraph)

    return {
        "title": title,
        "content": "\n\n".join(paragraphs)
    }


# Generate only ONE post
post = generate_social_post()

print("TITLE:", post["title"])
print("\nCONTENT:\n", post["content"])




from faker import Faker

fake = Faker()

# Generate random user details
user = {
    "name": fake.name(),
    "age": fake.random_int(min=18, max=60),
    "email": fake.email(),
    "address": fake.street_address(),
    "city": fake.city(),
    "country": fake.country()
}

print(user)
