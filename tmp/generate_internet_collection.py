"""
Booksaw Boutique Script: generate_internet_collection.py
Auxiliary script or logic module.
"""
import os
import json

def get_metadata(filename):
    # Mapping famous books from the real_covers directory
    # Using internal knowledge to restore accuracy
    mapping = {
        "1984": ("George Orwell", "Classic", "A haunting prophetic vision of the future."),
        "a_game_of_thrones": ("George R.R. Martin", "Fantasy", "The first book in the epic A Song of Ice and Fire series."),
        "a_little_life": ("Hanya Yanagihara", "Literary Fiction", "A tragic and beautiful story of friendship."),
        "alchemy": ("Paulo Coelho", "Philosophy", "A global phenomenon about following your heart."),
        "and_then_there_were_none": ("Agatha Christie", "Mystery", "The world's best-selling mystery novel."),
        "atomic_habits": ("James Clear", "Self-Help", "An easy and proven way to build good habits."),
        "becoming": ("Michelle Obama", "Biography", "An intimate powerful memoir by the former First Lady."),
        "beyond_good_and_evil": ("Friedrich Nietzsche", "Philosophy", "A seminal work on the nature of morality."),
        "blink": ("Malcolm Gladwell", "Psychology", "The power of thinking without thinking."),
        "born_a_crime": ("Trevor Noah", "Memoir", "Stories from a South African childhood."),
        "brave_new_world": ("Aldous Huxley", "Classic", "A dark vision of a highly controlled future."),
        "cant_hurt_me": ("David Goggins", "Self-Help", "Master your mind and defy the odds."),
        "clean_architecture": ("Robert C. Martin", "Technology", "A craftsman's guide to software structure."),
        "clean_code": ("Robert C. Martin", "Technology", "A handbook of agile software craftsmanship."),
        "dare_to_lead": ("Brené Brown", "Leadership", "Brave work. Tough conversations. Whole hearts."),
        "designing_dataintensive_applications": ("Martin Kleppmann", "Technology", "The big ideas behind reliable systems."),
        "dracula": ("Bram Stoker", "Horror", "The definitive gothic vampire novel."),
        "dune_v3": ("Frank Herbert", "Sci-Fi", "The masterpiece of planetary science fiction."),
        "educated": ("Tara Westover", "Memoir", "A memoir of struggle and survival."),
        "ego_is_the_enemy": ("Ryan Holiday", "Philosophy", "The fight to master our greatest internal opponent."),
        "enders_game": ("Orson Scott Card", "Sci-Fi", "The classic of military science fiction."),
        "essentialism": ("Greg McKeown", "Productivity", "The disciplined pursuit of less."),
        "fahrenheit_451": ("Ray Bradbury", "Classic", "A story of a future where books are burned."),
        "foundation": ("Isaac Asimov", "Sci-Fi", "The start of the greatest space epic of all time."),
        "frankenstein": ("Mary Shelley", "Horror", "The original promethean nightmare."),
        "gone_girl": ("Gillian Flynn", "Thriller", "A masterpiece of psychological suspense."),
        "harry_potter_and_the_sorcerers_stone": ("J.K. Rowling", "Fantasy", "The boy who lived."),
        "into_the_wild": ("Jon Krakauer", "Adventure", "A true story of survival and nature."),
        "jane_eyre": ("Charlotte Brontë", "Classic", "A powerful story of a woman's independence."),
        "keep_going": ("Austin Kleon", "Creativity", "10 ways to stay creative in good times and bad."),
        "life_of_pi": ("Yann Martel", "Fiction", "An extraordinary tale of survival at sea."),
        "mans_search_for_meaning": ("Viktor Frankl", "Psychology", "Finding hope in the darkest of times."),
        "me_before_you": ("Jojo Moyes", "Romance", "A heartbreakingly beautiful story of love."),
        "meditations": ("Marcus Aurelius", "Philosophy", "The timeless wisdom of a Roman Emperor."),
        "mistborn": ("Brandon Sanderson", "Fantasy", "The Final Empire must fall."),
        "moby_dick": ("Herman Melville", "Classic", "The hunt for the white whale."),
        "neuromancer": ("William Gibson", "Cyberpunk", "The novel that defined the matrix."),
        "obstacle_is_the_way": ("Ryan Holiday", "Philosophy", "Turning trials into triumph."),
        "outlander": ("Diana Gabaldon", "Romance", "A journey through time and the Scottish Highlands."),
        "outliers": ("Malcolm Gladwell", "Sociology", "The story of success."),
        "people_we_meet_on_vacation": ("Emily Henry", "Romance", "A perfect summer read."),
        "pride_and_prejudice": ("Jane Austen", "Classic", "The ultimate story of love and misunderstanding."),
        "range": ("David Epstein", "Development", "Why generalists triumph in a specialized world."),
        "rich_dad_poor_dad": ("Robert Kiyosaki", "Finance", "What the rich teach their kids about money."),
        "sapiens": ("Yuval Noah Harari", "History", "A brief history of humankind."),
        "shoe_dog": ("Phil Knight", "Business", "A memoir by the creator of Nike."),
        "show_your_work": ("Austin Kleon", "Creativity", "10 ways to share your creativity."),
        "snow_crash": ("Neal Stephenson", "Cyberpunk", "A wildly prescient near-future thriller."),
        "steal_like_an_artist": ("Austin Kleon", "Creativity", "10 things nobody told you about being creative."),
        "steve_jobs": ("Walter Isaacson", "Biography", "The exclusive biography."),
        "stillness_is_the_key": ("Ryan Holiday", "Philosophy", "Find your center in a chaotic world."),
        "talking_to_strangers": ("Malcolm Gladwell", "Psychology", "What we should know about people we don't know."),
        "the_4hour_workweek": ("Tim Ferriss", "Productivity", "Escape 9-5 and live anywhere."),
        "the_alchemist": ("Paulo Coelho", "Philosophy", "The global phenomenon about the pursuit of dreams."),
        "the_body_keeps_the_score": ("Bessel van der Kolk", "Psychology", "Healing from trauma."),
        "the_call_of_the_wild": ("Jack London", "Adventure", "A wild journey through the Klondike."),
        "the_catcher_in_the_rye": ("J.D. Salinger", "Classic", "The definitive novel of teenage rebellion."),
        "the_count_of_monte_cristo": ("Alexandre Dumas", "Adventure", "The greatest story of revenge."),
        "the_creative_act": ("Rick Rubin", "Creativity", "A way of being."),
        "the_daily_stoic": ("Ryan Holiday", "Philosophy", "366 days of Stoic wisdom."),
        "the_eye_of_the_world": ("Robert Jordan", "Fantasy", "The Wheel of Time turns."),
        "the_fault_in_our_stars": ("John Green", "YA Fiction", "A beautiful story of life and love."),
        "the_fellowship_of_the_ring": ("J.R.R. Tolkien", "Fantasy", "One ring to rule them all."),
        "the_girl_on_the_train": ("Paula Hawkins", "Mystery", "You don't know her, but she knows you."),
        "the_girl_with_the_dragon_tattoo": ("Stieg Larsson", "Thriller", "A dark and gripping mystery."),
        "the_great_gatsby": ("F. Scott Fitzgerald", "Classic", "The American dream unraveled."),
        "the_hobbit": ("J.R.R. Tolkien", "Fantasy", "There and back again."),
        "the_lean_startup": ("Eric Ries", "Business", "How today's entrepreneurs use continuous innovation."),
        "the_martian": ("Andy Weir", "Sci-Fi", "Science your way off Mars."),
        "the_master_and_margarita": ("Mikhail Bulgakov", "Classic", "A devilish visit to Moscow."),
        "the_midnight_library": ("Matt Haig", "Fiction", "Between life and death, there is a library."),
        "the_name_of_the_wind": ("Patrick Rothfuss", "Fantasy", "The first day of Kvothe's story."),
        "the_notebook": ("Nicholas Sparks", "Romance", "A love story for the ages."),
        "the_pragmatic_programmer": ("Andrew Hunt", "Technology", "Becoming a master developer."),
        "the_republic": ("Plato", "Philosophy", "The foundation of political theory."),
        "the_silent_patient": ("Alex Michaelides", "Thriller", "A shocking act of violence."),
        "the_subtle_art_of_not_giving_a_fck": ("Mark Manson", "Self-Help", "A counterintuitive approach to a good life."),
        "the_tipping_point": ("Malcolm Gladwell", "Sociology", "How little things make a big difference."),
        "the_war_of_art": ("Steven Pressfield", "Creativity", "Break through the blocks."),
        "the_way_of_kings": ("Brandon Sanderson", "Fantasy", "The Stormlight Archive begins."),
        "thinking_fast_and_slow": ("Daniel Kahneman", "Psychology", "Our two systems of thought."),
        "thinking_in_systems": ("Donella Meadows", "Science", "A primer for complex systems."),
        "to_kill_a_mockingbird": ("Harper Lee", "Classic", "A story of justice and childhood."),
        "treasure_island": ("Robert Louis Stevenson", "Adventure", "Buried treasure and pirates."),
        "wuthering_heights": ("Emily Brontë", "Classic", "A wild romance on the moors."),
        "zero_to_one": ("Peter Thiel", "Business", "Notes on startups, or how to build the future."),
    }

    base_name = filename.replace("premium_", "").replace(".jpg", "").replace(".png", "")
    data = mapping.get(base_name, (base_name.replace("_", " ").title(), "Boutique", "A curated selection for the discerning reader."))
    
    return {
        "title": base_name.replace("_", " ").title() if base_name not in mapping else base_name.replace("_", " ").title(),
        "author": data[0],
        "category": data[1],
        "description": data[2],
        "price": 29.99, # Luxury Base
        "previous_price": 45.00,
        "image_path": f"images/real_covers/{filename}",
        "is_featured": True if "alchemist" in base_name or "1984" in base_name or "dune" in base_name else False,
        "is_popular": True,
        "has_offer": True
    }

image_dir = 'static/images/real_covers/'
files = [f for f in os.listdir(image_dir) if f.endswith(('.jpg', '.png'))]

books = []
for f in files:
    books.append(get_metadata(f))

with open('books_internet_seed.json', 'w') as f:
    json.dump(books, f, indent=4)

print(f"Successfully reconstructed {len(books)} books into books_internet_seed.json")
